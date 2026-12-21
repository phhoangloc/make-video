"""Render vertical news shorts (1080x1920, 9:16) from a plan written by the create-short skill.

Usage: python make_shorts.py <plan.json>

plan.json:
{
  "out_dir": "<absolute folder for the MP4 files>",
  "voice": "vi-VN-NamMinhNeural",          (optional)
  "rate": "-5%", "pitch": "-5Hz",           (optional)
  "font": "Arial",   (optional, an installed font name)
  "music": "<absolute path to an mp3, or empty for no music>",  (optional)
  "items": [
    {"file": "short-01-dong-dat.mp4",
     "title": "Động đất M7,4 ngoài khơi Hokkaido",
     "narration": "Lời đọc tiếng Việt, đã viết sẵn, ngày viết bằng chữ.",
     "background": "<absolute path to a jpg/png>"}
  ]
}

Each item becomes one MP4 in out_dir. Captions are one line per sentence, timed by
character count across the voice length. The title stays at the top of the frame.
"""
import asyncio
import json
import re
import subprocess
import sys
from pathlib import Path

import edge_tts
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1080, 1920, 30
TAIL = 1.0          # seconds of picture after the voice ends
MUSIC_VOL = 0.12    # background music level under the voice
DEFAULT_VOICE = "vi-VN-NamMinhNeural"


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"ffmpeg failed: {' '.join(map(str, cmd[:4]))} ...")
    return r


def duration(path):
    """Read the length of a media file from ffmpeg's own report (no ffprobe needed)."""
    r = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    if not m:
        raise SystemExit(f"Cannot read duration of {path}")
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def ts(sec):
    """ASS timestamp h:mm:ss.cc"""
    cs = int(round(sec * 100))
    return f"{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}"


def sentences(text):
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
    return parts or [text.strip()]


def ass_escape(text):
    return text.replace("{", "(").replace("}", ")").replace("\n", " ")


def write_ass(path, title, caps, total, font, title_size=80, caption_size=56):
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{font},{title_size},&H0000D7FF,&H000000FF,&H00000000,&H99000000,-1,0,0,0,100,100,0,0,3,18,0,8,70,70,150,1
Style: Caption,{font},{caption_size},&H00FFFFFF,&H000000FF,&H00000000,&H99000000,0,0,0,0,100,100,0,0,3,14,0,2,70,70,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(header)
        f.write(f"Dialogue: 0,{ts(0)},{ts(total)},Title,,0,0,0,,{ass_escape(title)}\n")
        for start, end, text in caps:
            f.write(f"Dialogue: 0,{ts(start)},{ts(end)},Caption,,0,0,0,,{ass_escape(text)}\n")


async def synth(text, voice, rate, pitch, out_mp3, tries=5):
    # Edge TTS sometimes drops the connection before any audio (seen on long text); retry with a pause.
    for attempt in range(1, tries + 1):
        try:
            await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(out_mp3))
            return
        except Exception as e:  # noqa: BLE001
            if attempt == tries:
                raise SystemExit(f"Edge TTS failed after {tries} tries: {type(e).__name__}")
            print(f"Edge TTS retry {attempt}: {type(e).__name__}")
            await asyncio.sleep(2 * attempt)


def render_item(item, plan, work):
    slug = Path(item["file"]).stem
    wdir = work / slug
    wdir.mkdir(parents=True, exist_ok=True)
    voice_mp3 = wdir / "voice.mp3"
    voice = plan.get("voice", DEFAULT_VOICE)
    asyncio.run(synth(item["narration"], voice, plan.get("rate", "-5%"), plan.get("pitch", "-5Hz"), voice_mp3))

    voice_len = duration(voice_mp3)
    total = voice_len + TAIL

    # captions: split by sentence, time each by its share of the characters
    sents = sentences(item["narration"])
    weights = [len(s) for s in sents]
    caps, t = [], 0.0
    for s, w in zip(sents, weights):
        d = voice_len * w / sum(weights)
        caps.append((t, t + d, s))
        t += d

    font = plan.get("font", "Arial")  # a system font; libass finds it by name, no fontsdir needed
    write_ass(wdir / "cards.ass", item["title"], caps, total, font)

    music = plan.get("music") or ""
    silent = wdir / "silent.mp4"
    run([
        FFMPEG, "-y", "-loop", "1", "-i", str(Path(item["background"]).resolve()), "-t", f"{total:.3f}",
        "-filter_complex",
        f"[0:v]split=2[a][b];"
        f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:3[bg];"
        f"[b]scale={W}:-2[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2,"
        "subtitles=cards.ass,format=yuv420p[v]",
        "-map", "[v]", "-r", str(FPS), "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        str(silent.name),
    ], cwd=wdir)

    out = Path(plan["out_dir"]) / item["file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    fade_out = max(total - 2, 0)
    if music:
        audio = (
            f"[2:a]atrim=0:{total:.3f},asetpts=N/SR/TB,volume={MUSIC_VOL},"
            f"afade=t=in:st=0:d=1,afade=t=out:st={fade_out:.3f}:d=2[m];"
            f"[1:a][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]"
        )
        inputs = ["-i", silent.name, "-i", voice_mp3.name, "-stream_loop", "-1", "-i", music]
        amap = ["-map", "0:v", "-map", "[a]"]
    else:
        audio = "[1:a]anull[a]"
        inputs = ["-i", silent.name, "-i", voice_mp3.name]
        amap = ["-map", "0:v", "-map", "[a]"]
    run([
        FFMPEG, "-y", *inputs, "-filter_complex", audio, *amap,
        "-vf", "subtitles=cards.ass",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", str(out.resolve()),
    ], cwd=wdir)
    print(f"Done: {out} ({duration(out):.1f}s, {W}x{H})")
    return out


def main():
    plan_path = Path(sys.argv[1]).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    work = Path(plan["out_dir"]).resolve() / "_work"
    for item in plan["items"]:
        if not Path(item["background"]).exists():
            raise SystemExit(f"Missing background: {item['background']}")
        render_item(item, plan, work)


if __name__ == "__main__":
    main()

"""Build video.mp4 from the English script and the scene images.

Each scene, in order:
1. On-screen title card ("**On-screen text:**") is shown and read aloud first (if the scene has one).
2. Narration ("**Narration:**") is read phrase by phrase, with captions (bottom of the frame).
3. Retention card ("**Retention beat:**") is shown and read aloud at the end of the scene (if any).

Voice: Edge TTS, deep and slow. Pauses: 0.25 s after a comma, 1.0 s after a full stop, ? or !,
and 0.6 s at the end of each scene. Background music: ../../../../bmg, looped, low volume, faded.
Output: video.mp4 (1920x1080, 30 fps, H.264 + AAC), with static scene images (no zoom).
"""
import asyncio
import os
import re
import subprocess

import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "script-en.md")
IMAGES = os.path.join(HERE, "images")
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "video.mp4")
BGM = os.path.join(HERE, "..", "..", "..", "bmg", "leberch-nature-documentary-587286.mp3")
FONT_DIR_REL = "fonts"          # contains NotoSans.ttf (Google Fonts, Noto Sans)
FONT_NAME = "Noto Sans"

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"
VOICE = "en-US-ChristopherNeural"
RATE = "-15%"      # slower reading
PITCH = "-12Hz"    # deeper voice
COMMA_PAUSE = 0.25
STOP_PAUSE = 1.0
SCENE_PAUSE = 0.6  # silence after each scene
MUSIC_VOLUME = 0.15
FPS = 30
W, H = 1920, 1080
SR = 24000


def read_scenes(path):
    """Return a list of dicts: heading, onscreen, narration, retention (None if absent)."""
    scenes = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("### "):
                scenes.append({"heading": line[4:].strip(), "onscreen": None,
                               "narration": None, "retention": None})
            elif not scenes:
                continue
            elif line.startswith("**On-screen text:**"):
                scenes[-1]["onscreen"] = line.split(":**", 1)[1].strip().strip('"')
            elif line.startswith("**Narration:**"):
                scenes[-1]["narration"] = line.split(":**", 1)[1].strip()
            elif line.startswith("**Retention beat:**"):
                scenes[-1]["retention"] = line.split(":**", 1)[1].strip()
    return [s for s in scenes if s["narration"]]


def split_phrases(text):
    """Split into (phrase, pause_seconds) pairs. Commas get a short pause, sentence ends a long one."""
    parts = []
    for m in re.finditer(r"[^,.?!]+[,.?!]?", text):
        chunk = m.group(0).strip()
        if not chunk:
            continue
        end = chunk[-1]
        if end == ",":
            parts.append((chunk[:-1].strip(), COMMA_PAUSE))
        elif end in ".?!":
            parts.append((chunk[:-1].strip(), STOP_PAUSE))
        else:
            parts.append((chunk, 0.0))
    return [(p, s) for p, s in parts if p]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise SystemExit(f"ffmpeg failed ({r.returncode}):\n{r.stderr.decode('utf-8', 'replace')[-1500:]}")


def duration(path):
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return float(out)


async def tts(text, path):
    await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(path)


def silence(seconds, path):
    run([FFMPEG, "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono",
         "-t", f"{seconds:.3f}", "-c:a", "pcm_s16le", path])


def concat_audio(paths, out):
    listfile = out + ".txt"
    with open(listfile, "w", encoding="utf-8") as f:
        for p in paths:
            f.write(f"file '{os.path.abspath(p).replace(chr(92), '/')}'\n")
    run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", listfile,
         "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", out])


def ts_srt(sec):
    h, m = int(sec // 3600), int(sec % 3600 // 60)
    return f"{h:02d}:{m:02d}:{sec % 60:06.3f}".replace(".", ",")


def ts_ass(sec):
    h, m = int(sec // 3600), int(sec % 3600 // 60)
    return f"{h}:{m:02d}:{sec % 60:05.2f}"


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for n, (start, end, text) in enumerate(cues, 1):
            f.write(f"{n}\n{ts_srt(start)} --> {ts_srt(end)}\n{text}\n\n")


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{font},84,&H0000FFFF,&H000000FF,&H00C8C8C8,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,5,160,160,0,1
Style: Retention,{font},84,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,160,160,0,1
Style: Dim,{font},84,&H66000000,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


DIM_TEXT = "{\\an7\\pos(0,0)\\fad(400,400)\\p1}m 0 0 l 1920 0 1920 1080 0 1080{\\p0}"
CARD_MS = 600          # slide-up and fade-in duration for card text
CARD_RISE = 60         # px the text rises from below its resting position (1080p)


def write_ass(cards, path):
    """cards: list of (start, end, text, style) where style is 'Title' or 'Retention'.
    Each card darkens the frame (layer 0) and its text rises from below while fading in
    (layer 1, alpha 0 -> 1). Both fade out at the end of the card."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(ASS_HEADER.format(font=FONT_NAME))
        for start, end, text, style in cards:
            s, e = ts_ass(start), ts_ass(end)
            f.write(f"Dialogue: 0,{s},{e},Dim,,0,0,0,,{DIM_TEXT}\n")
            move = (f"{{\\an5\\move(960,{540 + CARD_RISE},960,540,0,{CARD_MS})"
                    f"\\fad({CARD_MS},400)}}")
            f.write(f"Dialogue: 1,{s},{e},{style},,0,0,0,,{move}{text}\n")


def narrate_scene(i, scene, wdir):
    """Return (wav path, total seconds incl. scene pause, captions, cards) for one scene.
    Times are relative to the start of this scene."""
    blocks = []
    if scene["onscreen"]:
        blocks.append(("card", "Title", scene["onscreen"]))
    blocks.append(("cap", None, scene["narration"]))
    if scene["retention"]:
        blocks.append(("card", "Retention", scene["retention"]))

    pieces, caps, cards, t, k = [], [], [], 0.0, 0
    for kind, style, text in blocks:
        block_start = t
        for phrase, pause in split_phrases(text):
            mp3 = os.path.join(wdir, f"s{i:02d}_p{k:03d}.mp3")
            k += 1
            asyncio.run(tts(phrase, mp3))
            wav = mp3[:-4] + ".wav"
            run([FFMPEG, "-y", "-i", mp3, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", wav])
            pieces.append(wav)
            d = duration(wav)
            if kind == "cap":
                caps.append((t, t + d, phrase))
            t += d
            if pause:
                sil = os.path.join(wdir, f"sil_{pause:.2f}.wav")
                if not os.path.exists(sil):
                    silence(pause, sil)
                pieces.append(sil)
                t += pause
        if kind == "card":
            cards.append((block_start, t, text, style))

    scene_wav = os.path.join(wdir, f"scene_{i:02d}.wav")
    concat_audio(pieces, scene_wav)
    end_sil = os.path.join(wdir, f"sil_{SCENE_PAUSE:.2f}.wav")
    silence(SCENE_PAUSE, end_sil)
    padded = os.path.join(wdir, f"scene_{i:02d}_padded.wav")
    concat_audio([scene_wav, end_sil], padded)
    return padded, duration(padded), caps, cards


def main():
    os.makedirs(WORK, exist_ok=True)

    scenes = read_scenes(SCRIPT)
    images = sorted(f for f in os.listdir(IMAGES) if f.endswith(".png"))
    if len(images) != len(scenes):
        raise SystemExit(f"Mismatch: {len(scenes)} narrated scenes vs {len(images)} images")

    os.chdir(HERE)  # subtitle paths below are relative to the output folder
    clip_paths, audio_paths = [], []
    caps_all, cards_all, total_len = [], [], 0.0
    for i, (scene, img) in enumerate(zip(scenes, images)):
        wav, total, caps, cards = narrate_scene(i, scene, WORK)
        audio_paths.append(wav)
        caps_all += [(s + total_len, e + total_len, t) for s, e, t in caps]
        cards_all += [(s + total_len, e + total_len, t, st) for s, e, t, st in cards]
        total_len += total
        clip = os.path.join(WORK, f"clip_{i:02d}.mp4")
        run([
            FFMPEG, "-y", "-loop", "1", "-i", os.path.join(IMAGES, img),
            "-vf", f"scale={W}:{H},format=yuv420p", "-r", str(FPS),
            "-t", f"{total:.3f}", "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", clip,
        ])
        clip_paths.append(clip)
        print(f"[{i:02d}] {scene['heading']} -> {img} ({total:.1f}s, {len(cards)} card(s))")

    silent = os.path.join(WORK, "silent.mp4")
    listfile = os.path.join(WORK, "clips.txt")
    with open(listfile, "w", encoding="utf-8") as f:
        for p in clip_paths:
            f.write(f"file '{os.path.abspath(p).replace(chr(92), '/')}'\n")
    run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", silent])

    narration = os.path.join(WORK, "narration.wav")
    concat_audio(audio_paths, narration)

    srt = os.path.join(WORK, "subs.srt")
    write_srt(caps_all, srt)
    ass = os.path.join(WORK, "cards.ass")
    write_ass(cards_all, ass)

    sub_style = (
        # libass scales these to the frame: PlayRes defaults to 384x288, so 1080p = x3.75.
        f"FontName={FONT_NAME},FontSize=16,PrimaryColour=&H00FFFFFF,"
        # BorderStyle 3 draws an opaque box in OutlineColour: &H80 alpha = 50% black background.
        "OutlineColour=&H80000000,BackColour=&H80000000,BorderStyle=3,"
        "Outline=6,Shadow=0,Alignment=2,MarginV=16"
    )
    rel = lambda p: os.path.relpath(p, HERE).replace(chr(92), "/")
    # Captions (SRT, bottom) and title/retention cards (ASS, centre, 1920x1080 PlayRes).
    vf = (
        f"subtitles={rel(srt)}:fontsdir={FONT_DIR_REL}:force_style='{sub_style}',"
        f"subtitles={rel(ass)}:fontsdir={FONT_DIR_REL}"
    )

    fade_out_start = max(total_len - 4, 0)
    music = (
        f"[2:a]atrim=0:{total_len:.3f},asetpts=N/SR/TB,"
        f"volume={MUSIC_VOLUME},afade=t=in:st=0:d=2,afade=t=out:st={fade_out_start:.3f}:d=4[m];"
        f"[1:a][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]"
    )
    run([
        FFMPEG, "-y", "-i", silent, "-i", narration, "-stream_loop", "-1", "-i", BGM,
        "-filter_complex", music,
        "-map", "0:v", "-map", "[a]",
        "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{total_len:.3f}",
        OUT,
    ])
    print(f"Done: {OUT} ({duration(OUT):.1f}s)")


if __name__ == "__main__":
    main()

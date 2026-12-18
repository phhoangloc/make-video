"""Render the finished MP4 directly with ffmpeg (no DaVinci Resolve, no burned-in subtitles).

Steps:
1. Narration: each scene's voice is padded/trimmed to its clip length and joined.
2. Mix: narration + funny music bed (already at -30 LUFS, so no extra gain).
3. Picture: scene clips joined and frame-doubled from 8 fps to 24 fps (stepped look kept).
4. Mux to output/tin-nhat-hom-nay-ngay-08-12-2026.mp4.

The subtitle file assets/audio/subtitles.srt is kept separately and is not burned in.

Usage: python render_video.py
"""
import re, subprocess
from pathlib import Path
import imageio_ffmpeg

ROOT = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
CLIPS = ROOT / "assets" / "clips"
AUD = ROOT / "assets" / "audio"
MUSIC = AUD / "music-funny-30lufs.wav"
OUT_DIR = ROOT / "output"
OUT = OUT_DIR / "tin-nhat-hom-nay-ngay-08-12-2026.mp4"
TMP = ROOT / "assets" / "clips" / "_render"


def dur(p):
    e = subprocess.run([FF, "-i", str(p)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    clips = sorted(CLIPS.glob("scene-*.mp4"))
    names = [c.stem.split("-")[1] for c in clips]
    durs = [dur(c) for c in clips]
    total = sum(durs)

    # 1-2. narration joined to clip lengths, mixed with the music bed
    inputs, fc = [], []
    for i, n in enumerate(names):
        inputs += ["-i", str(AUD / f"scene-{n}.mp3")]
        fc.append(f"[{i}:a]apad,atrim=0:{durs[i]:.3f},asetpts=PTS-STARTPTS[a{i}]")
    N = len(names)
    fc.append("".join(f"[a{i}]" for i in range(N)) + f"concat=n={N}:v=0:a=1[narr]")
    inputs += ["-i", str(MUSIC)]
    fc.append(f"[narr][{N}:a]amix=inputs=2:duration=first:normalize=0[mix]")
    mix = TMP / "mix.wav"
    subprocess.run([FF, "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
                    "-map", "[mix]", "-t", f"{total:.3f}", "-ar", "44100", "-ac", "2", str(mix)], check=True)

    # 3. picture: join clips and double frames 8 -> 24 fps
    lst = TMP / "clips.txt"
    lst.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
    picture = TMP / "picture.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-vf", "fps=24", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-an", str(picture)], check=True)

    # 4. mux
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(picture), "-i", str(mix),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.3f}", "-movflags", "+faststart", str(OUT)], check=True)
    print(OUT, f"{dur(OUT):.2f}s")


if __name__ == "__main__":
    main()

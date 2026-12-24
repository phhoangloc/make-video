"""Render a YouTube Shorts hook (1080x1920, 9:16) from the Angkor video's first scene.

Reuses the narration, pauses, captions and title card from ../build_video.py.
The 16:9 hook image is placed over a blurred copy of itself to fill the vertical frame.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, OUTPUT)
import build_video as bv  # noqa: E402  (shared TTS, pauses, captions, card timing)

IMAGE = os.path.join(OUTPUT, "images", sorted(os.listdir(os.path.join(OUTPUT, "images")))[0])  # first shot of the hook
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "angkor-hook-short.mp4")
FONT_DIR = "../fonts"  # relative to HERE (ffmpeg runs with HERE as cwd)
FONT = bv.FONT_NAME
W, H = 1080, 1920
FPS = 30

SCRIPT = bv.SCRIPT  # the hook is the first scene of script-en.md (narration, optional on-screen text, retention beat)

ASS_HEADER = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{FONT},78,&H00FFFFFF,&H000000FF,&H00C8C8C8,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,5,80,80,0,1
Style: Retention,{FONT},78,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,80,80,0,1
Style: Dim,{FONT},78,&H66000000,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
DIM_TEXT = f"{{\\an7\\pos(0,0)\\fad(400,400)\\p1}}m 0 0 l {W} 0 {W} {H} 0 {H}{{\\p0}}"


def write_short_ass(cards, path):
    """Title card: dim the frame, rise 60 px from below the centre, fade in over 0.6 s."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(ASS_HEADER)
        for start, end, text, style in cards:
            s, e = bv.ts_ass(start), bv.ts_ass(end)
            f.write(f"Dialogue: 0,{s},{e},Dim,,0,0,0,,{DIM_TEXT}\n")
            move = f"{{\\an5\\move({W // 2},{H // 2 + 60},{W // 2},{H // 2},0,{bv.CARD_MS})\\fad({bv.CARD_MS},400)}}"
            f.write(f"Dialogue: 1,{s},{e},{style},,0,0,0,,{move}{text}\n")


def main():
    os.makedirs(WORK, exist_ok=True)
    os.chdir(HERE)

    scene = bv.read_scenes(SCRIPT)[0]  # the Hook scene
    wav, total, caps, cards = bv.narrate_scene(0, scene, WORK)

    silent = os.path.join(WORK, "silent.mp4")
    bv.run([
        bv.FFMPEG, "-y", "-loop", "1", "-i", IMAGE, "-t", f"{total:.3f}",
        "-filter_complex",
        f"[0:v]split=2[a][b];"
        f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:3[bg];"
        f"[b]scale={W}:-2[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]",
        "-map", "[v]", "-r", str(FPS), "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", silent,
    ])

    srt = os.path.join(WORK, "subs.srt")
    bv.write_srt(caps, srt)
    ass = os.path.join(WORK, "cards.ass")
    write_short_ass(cards, ass)

    # Captions: FontSize 7 ~ 47 px on a 1920-high frame (libass scales from 288 px).
    sub_style = (
        f"FontName={FONT},FontSize=7,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H80000000,BackColour=&H80000000,BorderStyle=3,"
        "Outline=2,Shadow=0,Alignment=2,MarginV=260"
    )
    vf = (
        f"subtitles=work/subs.srt:fontsdir={FONT_DIR}:force_style='{sub_style}',"
        f"subtitles=work/cards.ass:fontsdir={FONT_DIR}"
    )
    fade_out = max(total - 2, 0)
    music = (
        f"[2:a]atrim=0:{total:.3f},asetpts=N/SR/TB,volume={bv.MUSIC_VOLUME},"
        f"afade=t=in:st=0:d=1,afade=t=out:st={fade_out:.3f}:d=2[m];"
        f"[1:a][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]"
    )
    bv.run([
        bv.FFMPEG, "-y", "-i", silent, "-i", wav, "-stream_loop", "-1", "-i", bv.BGM,
        "-filter_complex", music,
        "-map", "0:v", "-map", "[a]",
        "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", OUT,
    ])
    print(f"Done: {OUT} ({bv.duration(OUT):.1f}s, {W}x{H})")


if __name__ == "__main__":
    main()

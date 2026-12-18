"""Render the picture for each scene (8 fps stepped), then write the subtitle file.

Each scene = one library background (folk-art, from image-source/backgrounds/) with a
lower-third caption that steps in 0.5 s after the scene starts. The picture stays
on one framing for the whole scene (no zoom or pan).

Usage: python build_video.py [scene ...]   (default: all scenes)
Writes assets/clips/scene-NN.mp4 (no audio) and assets/audio/subtitles.srt.
"""
import json, math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).parent
PROJECT = ROOT.parents[1]                      # make_video/
LIB = PROJECT / "image-source" / "backgrounds"
AUD = ROOT / "assets" / "audio"
CLIPS = ROOT / "assets" / "clips"
TMPD = ROOT / "assets" / "clips" / "_frames"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

W, H, FPS = 1920, 1080, 8
SCENE_PAD = 0.3
REVEAL = 0.5                                   # caption appears 0.5 s after scene start

FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_SERIF = "C:/Windows/Fonts/georgiab.ttf"

BG = {
    1: "container-port-folk.png",
    2: "central-bank-street-folk.png",
    3: "container-port-folk.png",
    4: "supermarket-prices-folk.png",
    5: "supercomputer-hall-folk.png",
    6: "court-scales-hall-folk.png",
    7: "school-morning-gate-folk.png",
    8: "factory-trainees-folk.png",
    9: "summit-photo-line-folk.png",
    10: "diet-building-folk.png",
    11: "hanoi-station-dawn-folk.png",
    12: "river-high-tide-dawn-folk.png",
}

CAPTION = {
    1: ("KINH TẾ NHẬT BẢN", "Ngày 8 tháng 12 năm 2026"),
    2: ("GDP QUÝ III", "-0,8% theo năm (sơ bộ: -0,1%)"),
    3: ("XUẤT KHẨU RÒNG", "Kéo tăng trưởng xuống 0,7 điểm"),
    4: ("TIÊU DÙNG & ĐẦU TƯ", "Tiêu dùng -0,2%  ·  Đầu tư +1,8%"),
    5: ("TRIỂN VỌNG", "Các nhà kinh tế: gần như không tăng trưởng"),
    6: ("DỰ BÁO CỦA PHÓNG VIÊN", "BOJ tăng lãi suất lên 1,5%: khả năng cao"),
    7: ("MẠNG XÃ HỘI TRẺ EM", "Không cấm trên toàn quốc"),
    8: ("XE CỦA NĂM 2026–2027", "Nissan Elgrand: 1.135 điểm"),
    9: ("NHẬT – MỸ", "Phối hợp về đồng yên"),
    10: ("CHI QUỐC PHÒNG 5 NĂM", "Đang điều chỉnh, chưa quyết định"),
    11: ("TỔNG HỢP", "Tăng trưởng, lạm phát và an ninh"),
    12: ("Ý KIẾN CỦA BẠN", "Ưu tiên tăng trưởng hay kiểm soát lạm phát?"),
}


def cover(img):
    """Scale to fill 1920x1080 and crop centred."""
    s = max(W / img.width, H / img.height)
    img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H)).convert("RGB")


def base_frame(scene):
    img = cover(Image.open(LIB / BG[scene]))
    # darken the lower third so the caption reads clearly
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(shade)
    for y in range(H // 2, H):
        a = int(170 * (y - H // 2) / (H // 2))
        d.line([(0, y), (W, y)], fill=(10, 8, 6, a))
    return Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB")


def caption_frame(base, scene):
    img = base.copy()
    d = ImageDraw.Draw(img)
    title, sub = CAPTION[scene]
    f_title = ImageFont.truetype(FONT_BOLD, 46)
    f_sub = ImageFont.truetype(FONT_BOLD, 56)   # Georgia lacks some Vietnamese diacritics
    x0, y0, x1, y1 = 90, H - 250, 1250, H - 90
    d.rectangle([x0, y0, x1, y1], fill=(20, 18, 16))
    d.rectangle([x0, y0, x0 + 10, y1], fill=(196, 58, 40))      # vermilion accent
    d.text((x0 + 40, y0 + 22), title, font=f_title, fill=(232, 220, 196))
    d.text((x0 + 40, y0 + 80), sub, font=f_sub, fill=(255, 250, 240))
    return img


def build_scene(scene, dur):
    TMPD.mkdir(parents=True, exist_ok=True)
    base = base_frame(scene)
    stills = {"a": base, "b": caption_frame(base, scene)}
    paths = {}
    for k, im in stills.items():
        p = TMPD / f"s{scene:02d}_{k}.png"
        im.save(p)
        paths[k] = p
    # frame-accurate timing: a for REVEAL seconds, then b for the rest
    lst = TMPD / f"list{scene:02d}.txt"
    lst.write_text(
        f"file '{paths['a'].as_posix()}'\nduration {REVEAL}\n"
        f"file '{paths['b'].as_posix()}'\nduration {dur - REVEAL}\n"
        f"file '{paths['b'].as_posix()}'\n",
        encoding="utf-8")
    out = CLIPS / f"scene-{scene:02d}.mp4"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "16", "-r", str(FPS), "-t", f"{dur:.3f}", "-an", str(out)], check=True)
    return out


def duration(path):
    import re
    err = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(scenes):
    """Subtitles on the timeline clock: one cue per sentence, split inside each
    phrase in proportion to its length, wrapped to about 60 characters."""
    import re, textwrap
    cues, offset, idx = [], 0.0, 1
    for n in scenes:
        clip_dur = duration(CLIPS / f"scene-{n:02d}.mp4")
        for ph in json.loads((AUD / f"scene-{n:02d}.json").read_text(encoding="utf-8")):
            sents = [s for s in re.split(r"(?<=[.?!])\s+", ph["text"].strip()) if s]
            total = sum(len(s) for s in sents)
            t0, span = ph["start"], ph["end"] - ph["start"]
            for s in sents:
                t1 = t0 + span * len(s) / total
                body = "\n".join(textwrap.wrap(s, 60))
                cues.append(f"{idx}\n{srt_time(offset + t0)} --> {srt_time(offset + t1)}\n{body}\n")
                idx += 1
                t0 = t1
        offset += clip_dur
    (AUD / "subtitles.srt").write_text("\n".join(cues), encoding="utf-8")
    return offset


if __name__ == "__main__":
    targets = [int(a) for a in sys.argv[1:]] or list(BG)
    CLIPS.mkdir(parents=True, exist_ok=True)
    for n in targets:
        dur = duration(AUD / f"scene-{n:02d}.mp3") + SCENE_PAD
        out = build_scene(n, dur)
        print(out.name, f"{duration(out):.2f}s", flush=True)
    if len(targets) == len(BG):
        total = write_srt(sorted(BG))
        print("subtitles.srt written, total", f"{total:.2f}s")

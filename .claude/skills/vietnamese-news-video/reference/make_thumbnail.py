"""Make a 1280x720 YouTube thumbnail for a news bulletin (house style, no Figma credits).

Edit the THUMB dict below for each video, then run: python make_thumbnail.py
Output: output/thumbnail-<slug>.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
PROJECT = ROOT.parents[1]
W, H = 1280, 720
BOLD = "C:/Windows/Fonts/arialbd.ttf"
SERIF = "C:/Windows/Fonts/georgiab.ttf"   # numbers only: Georgia lacks some Vietnamese diacritics

THUMB = {
    "slug": "tin-nhat-hom-nay-ngay-08-12-2026",
    "background": "container-port-folk.png",    # file in image-source/backgrounds/
    "tag": "NGÀY 8 THÁNG 12 · NHẬT BẢN",          # small red label, dates in words
    "title": ["KINH TẾ", "NHẬT BẢN"],            # up to two big lines
    "number": "-0,8%",                           # the one figure to highlight (optional, "" to skip)
    "subline": "GDP quý III suy giảm sâu hơn dự kiến",
}


def cover(img):
    s = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def make(cfg):
    img = cover(Image.open(PROJECT / "image-source" / "backgrounds" / cfg["background"]).convert("RGB"))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(shade)
    for x in range(W):                            # dark on the left for text contrast
        d.line([(x, 0), (x, H)], fill=(12, 10, 8, int(215 * max(0.0, 1 - x / (W * 0.75)))))
    img = Image.alpha_composite(img.convert("RGBA"), shade)
    d = ImageDraw.Draw(img)

    f_tag = ImageFont.truetype(BOLD, 40)
    w = d.textlength(cfg["tag"], font=f_tag)
    d.rectangle([70, 70, 92 + w + 22, 124], fill=(196, 58, 40))
    d.text((92, 80), cfg["tag"], font=f_tag, fill=(255, 248, 235))

    y = 170
    for line in cfg["title"]:
        d.text((70, y), line, font=ImageFont.truetype(BOLD, 104), fill=(255, 250, 240))
        y += 100
    if cfg["number"]:
        d.text((70, y + 25), cfg["number"], font=ImageFont.truetype(SERIF, 150), fill=(232, 88, 60))
        y += 150
    d.text((70, y + 40), cfg["subline"], font=ImageFont.truetype(BOLD, 40), fill=(232, 220, 196))
    d.rectangle([70, 610, 1210, 616], fill=(196, 58, 40))

    out = ROOT / "output" / f"thumbnail-{cfg['slug']}.png"
    out.parent.mkdir(exist_ok=True)
    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    make(THUMB)

#!/usr/bin/env python3
"""Pinterest assets for JapanAtlas (Etsy) workbooks.

Builds, in the listing images' design system (navy #1E3A56 / teal /
orange, Noto Sans JP):
  * 6 image pins, 1000x1500 PNG (2 per product) - big English headline,
    badge pill, real workbook page, shop footer.
  * 3 video pins - the 1080x810 listing videos reframed onto a static
    1080x1350 (4:5) navy canvas with headline band on top and a
    JapanAtlas brand band at the bottom. Silent MP4, ~10 s.

Run: workbook/.venv/bin/python pinterest/make_pins.py
"""
import io
import os
import subprocess

import pymupdf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WB = os.path.join(ROOT, "workbook")
FONTS = os.path.join(WB, "fonts")
OUT = os.path.join(ROOT, "pinterest")

NAVY = (30, 58, 86)          # #1E3A56
NAVY_D = (23, 45, 68)
TEAL = (46, 125, 107)
ORANGE = (245, 166, 35)
WHITE = (255, 255, 255)
MUTED = (185, 201, 218)


def font(size, bold=True):
    name = "NotoSansJP-Bold.ttf" if bold else "NotoSansJP-Regular.ttf"
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_headline(draw, text, max_w, max_lines=3, start=78):
    size = start
    while size > 30:
        fnt = font(size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 4
    return font(30), wrap(draw, text, font(30), max_w)


def centered(draw, cx, y, text, fnt, fill):
    bb = draw.textbbox((0, 0), text, font=fnt)
    draw.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), text, font=fnt, fill=fill)
    return bb[3] - bb[1]


def pill(draw, cx, y, text, fill, txt_color, fnt):
    bb = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 44, 20
    w, h = tw + pad_x * 2, th + pad_y * 2
    draw.rounded_rectangle([cx - w / 2, y, cx + w / 2, y + h], radius=h / 2, fill=fill)
    draw.text((cx - tw / 2 - bb[0], y + pad_y - bb[1]), text, font=fnt, fill=txt_color)
    return h


def render_page(doc, pno_1based, width):
    page = doc[pno_1based - 1]
    zoom = (width / page.rect.width) * 2  # render 2x, downscale for crispness
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    h = round(img.height * width / img.width)
    return img.resize((width, h), Image.LANCZOS)


def shadow(canvas, box, radius=24, alpha=110):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle(box, radius=6, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), sh).convert("RGB"), (0, 0))


# ---------------------------------------------------------------- image pins
PW, PH = 1000, 1500

IMAGE_PINS = [
    dict(out="pin-kana-1.png", pdf="japanese-kana-workbook-v3.pdf", page=3,
         headline="Learn Hiragana & Katakana — Stroke Order Practice",
         badge="102 PAGES • PRINTABLE PDF"),
    dict(out="pin-kana-2.png", pdf="japanese-kana-workbook-v3.pdf", page=50,
         headline="Kana Charts, Tracing & Reading Quizzes for Beginners",
         badge="ALL 92 KANA • HIRAGANA + KATAKANA"),
    dict(out="pin-kanji-1.png", pdf="japanese-kanji-n5-workbook-v3.pdf", page=21,
         headline="103 JLPT N5 Kanji with Stroke Order",
         badge="115 PAGES • PRINTABLE PDF"),
    dict(out="pin-kanji-2.png", pdf="japanese-kanji-n5-workbook-v3.pdf", page=5,
         headline="Master N5 Kanji — Readings, Meanings & Quizzes",
         badge="JLPT N5 • BEGINNER FRIENDLY"),
    dict(out="pin-vocab-1.png", pdf="japanese-vocab-n5-workbook-v4.2.pdf", page=26,
         headline="674 JLPT N5 Words in 20 Themed Units",
         badge="157 PAGES • PRINTABLE PDF"),
    dict(out="pin-vocab-2.png", pdf="japanese-vocab-n5-workbook-v4.2.pdf", page=83,
         headline="N5 Vocabulary with Furigana, Romaji & Example Sentences",
         badge="QUIZZES + REVIEW TESTS + ANSWER KEY"),
]


def image_pin(spec):
    canvas = Image.new("RGB", (PW, PH), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, PW, 14], fill=TEAL)
    d.rectangle([0, PH - 14, PW, PH], fill=ORANGE)

    fnt, lines = fit_headline(d, spec["headline"], 900)
    lh = int(fnt.size * 1.22)
    y = 52
    for line in lines:
        centered(d, PW / 2, y, line, fnt, WHITE)
        y += lh
    y += 16
    y += pill(d, PW / 2, y, spec["badge"], ORANGE, NAVY_D, font(36)) + 26

    doc = pymupdf.open(os.path.join(WB, spec["pdf"]))
    page_w = 740
    pg = render_page(doc, spec["page"], page_w)
    doc.close()
    x = (PW - page_w) // 2
    shadow(canvas, [x + 10, y + 14, x + page_w + 10, y + pg.height + 14])
    canvas.paste(pg, (x, y))

    d = ImageDraw.Draw(canvas)
    centered(d, PW / 2, PH - 78, "JapanAtlas • Printable PDF Workbook", font(34), MUTED)
    canvas.save(os.path.join(OUT, spec["out"]))
    print("image pin:", spec["out"], f"(page {spec['page']} of {spec['pdf']})")


# ---------------------------------------------------------------- video pins
VW, VH = 1080, 1350
VIDEO_Y = 240  # 1080x810 source occupies y 240..1050

VIDEO_PINS = [
    dict(out="pin-kana-video.mp4", src="kana-workbook-listing-video.mp4",
         headline="Hiragana & Katakana Stroke Order Practice",
         sub="Printable PDF Workbook • 102 Pages • Instant Download"),
    dict(out="pin-kanji-video.mp4", src="kanji-workbook-listing-video.mp4",
         headline="JLPT N5 Kanji — Stroke Order & Tracing",
         sub="Printable PDF Workbook • 115 Pages • Instant Download"),
    dict(out="pin-vocab-video.mp4", src="vocab-workbook-listing-video.mp4",
         headline="674 JLPT N5 Words — Themed Units & Quizzes",
         sub="Printable PDF Workbook • 157 Pages • Instant Download"),
]


def video_background(spec):
    bg = Image.new("RGB", (VW, VH), NAVY)
    d = ImageDraw.Draw(bg)
    d.rectangle([0, 0, VW, 12], fill=TEAL)
    d.rectangle([0, VH - 12, VW, VH], fill=ORANGE)

    fnt, lines = fit_headline(d, spec["headline"], 980, max_lines=2, start=62)
    lh = int(fnt.size * 1.22)
    total = lh * len(lines)
    y = (VIDEO_Y - 26 - total) / 2 + 12
    for line in lines:
        centered(d, VW / 2, y, line, fnt, WHITE)
        y += lh
    d.rectangle([0, VIDEO_Y - 8, VW, VIDEO_Y - 2], fill=ORANGE)

    # bottom brand band (below the video area, y 1050..1350)
    centered(d, VW / 2, 1096, "JapanAtlas", font(68), WHITE)
    centered(d, VW / 2, 1200, spec["sub"], font(37), MUTED)
    centered(d, VW / 2, 1262, "Tap the link to shop on Etsy", font(37), ORANGE)
    path = os.path.join("/tmp", "pin_bg_" + spec["out"] + ".png")
    bg.save(path)
    return path


def video_pin(spec):
    bg = video_background(spec)
    src = os.path.join(ROOT, "videos", spec["src"])
    out = os.path.join(OUT, spec["out"])
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-i", bg,
        "-i", src,
        "-filter_complex", f"[0:v][1:v]overlay=0:{VIDEO_Y}:shortest=1,format=yuv420p",
        "-t", "10", "-an",
        "-c:v", "libx264", "-r", "30", "-crf", "20", "-movflags", "+faststart",
        out,
    ], check=True)
    print("video pin:", spec["out"], "<-", spec["src"])


def main():
    os.makedirs(OUT, exist_ok=True)
    for spec in IMAGE_PINS:
        image_pin(spec)
    for spec in VIDEO_PINS:
        video_pin(spec)


if __name__ == "__main__":
    main()

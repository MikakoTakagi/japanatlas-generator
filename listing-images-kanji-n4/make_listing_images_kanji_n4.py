#!/usr/bin/env python3
"""Etsy listing images for the JLPT N4 Kanji Workbook v3 (2700x2025, 4:3).
Same design language and composition as the N5 kanji workbook's listing
images (make_listing_images_kanji_v5.py), generated entirely from the
v3 PDF so every page shown matches the corrected data.

Pages used (1-based PDF pages; cover=1, how-to=2, chart=3-9,
practice=10-190, quizzes=191-194, answer key=195, credits=196):
  main.png     cover p.1
  chart.png    chart pp.3-4 (spread)
  practice.png practice page of 明 (No.19) p.28
  steps.png    practice page of 題 (No.27, 18 strokes) p.36
  quiz.png     Quiz 1 - Word Reading p.191
  sample1.png  practice page of 犬 (No.175) p.184
  sample2.png  chart last page p.9
  sample3.png  Quiz 2 - Word Reading p.192
The listing video uses different pages again (旅 p.161, chart p.5,
Quiz 4 p.194, answer key p.195), so samples never duplicate it.
"""
import io
import os
import pymupdf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WB = "/home/hatch/workspace/goals/5-etsy-pdf/workbook"
OUT = "/home/hatch/workspace/goals/5-etsy-pdf/listing-images-kanji-n4"
FONT_BOLD = f"{WB}/fonts/NotoSansJP-Bold.ttf"
FONT_REG = f"{WB}/fonts/NotoSansJP-Regular.ttf"

W, H = 2700, 2025
NAVY = (30, 58, 86)
NAVY_D = (23, 45, 68)
TEAL = (46, 125, 107)
ORANGE = (245, 166, 35)
CREAM = (247, 243, 236)
WHITE = (255, 255, 255)
INK = (38, 50, 66)
PAGES = 196

doc = pymupdf.open(f"{WB}/japanese-kanji-n4-workbook-v3.pdf")


def render_page(pno, height):
    page = doc[pno]
    zoom = (height / page.rect.height) * 2
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    w = round(img.width * height / img.height)
    return img.resize((w, height), Image.LANCZOS)


def shadow(canvas, box, radius=28, alpha=110):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle(box, radius=6, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), sh).convert("RGB"), (0, 0))


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def pill(draw, xy, text, fill, txt_color, fnt, pad_x=52, pad_y=26):
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    w, h = tw + pad_x * 2, th + pad_y * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, font=fnt, fill=txt_color)
    return w, h


def fit_font(draw, text, max_w, start=104, pad_x=52):
    size = start
    while size > 40:
        fnt = font(size)
        tw = draw.textbbox((0, 0), text, font=fnt)[2]
        if tw + pad_x * 2 <= max_w:
            return fnt
        size -= 4
    return font(40)


def main_img():
    canvas = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 26], fill=TEAL)
    d.rectangle([0, H - 26, W, H], fill=ORANGE)
    cover = render_page(0, H - 190)
    cx, cy = 90, 95
    shadow(canvas, [cx + 14, cy + 18, cx + cover.width + 14, cy + cover.height + 18])
    canvas.paste(cover, (cx, cy))
    d = ImageDraw.Draw(canvas)
    rx = cx + cover.width + 105
    r = 205
    bcx, bcy = rx + r + 10, 300
    d.ellipse([bcx - r, bcy - r, bcx + r, bcy + r], fill=ORANGE)
    f1 = font(118)
    t = str(PAGES)
    bb = d.textbbox((0, 0), t, font=f1)
    d.text((bcx - (bb[2] - bb[0]) / 2 - bb[0], bcy - 118 - bb[1]), t, font=f1, fill=NAVY_D)
    f2 = font(84)
    t = "PAGES"
    bb = d.textbbox((0, 0), t, font=f2)
    d.text((bcx - (bb[2] - bb[0]) / 2 - bb[0], bcy + 12 - bb[1]), t, font=f2, fill=NAVY_D)
    max_w = W - rx - 70
    y = 640
    _, h1 = pill(d, (rx, y), "JLPT N4 Kanji", TEAL, WHITE,
                 fit_font(d, "JLPT N4 Kanji", max_w))
    y += h1 + 70
    pill(d, (rx, y), "Stroke Order & Tracing", WHITE, NAVY,
         fit_font(d, "Stroke Order & Tracing", max_w))
    d.text((rx + 6, H - 235), "Printable PDF Workbook", font=font(62), fill=(178, 198, 216))
    canvas.save(f"{OUT}/main.png")


def chart_img():
    canvas = Image.new("RGB", (W, H), CREAM)
    gap = 46
    pw = (W - gap - 120) // 2
    ph = round(pw * 792 / 612)
    y = (H - ph) // 2
    for i, pno in enumerate((2, 3)):  # chart pages 3-4 (1-based)
        pg = render_page(pno, ph)
        x = 60 + i * (pw + gap)
        shadow(canvas, [x + 10, y + 14, x + pw + 10, y + ph + 14])
        canvas.paste(pg, (x, y))
    d = ImageDraw.Draw(canvas, "RGBA")
    cx = W // 2
    for off in range(26):
        a = int(46 * (1 - off / 26))
        d.line([cx - 23 + off, y, cx - 23 + off, y + ph], fill=(0, 0, 0, a))
        d.line([cx + 23 - off, y, cx + 23 - off, y + ph], fill=(0, 0, 0, a))
    canvas.convert("RGB").save(f"{OUT}/chart.png")


def page_img(pno, name):
    canvas = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 22], fill=TEAL)
    d.rectangle([0, H - 22, W, H], fill=ORANGE)
    pg = render_page(pno, H - 150)
    x = (W - pg.width) // 2
    y = 75
    shadow(canvas, [x + 12, y + 16, x + pg.width + 12, y + pg.height + 16])
    canvas.paste(pg, (x, y))
    canvas.save(f"{OUT}/{name}")


def features_img():
    canvas = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 26], fill=TEAL)
    d.rectangle([0, H - 26, W, H], fill=ORANGE)
    card = [130, 130, W - 130, H - 130]
    d.rounded_rectangle(card, radius=42, fill=WHITE)
    f_title = font(150)
    t = "What's Inside"
    bb = d.textbbox((0, 0), t, font=f_title)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 218 - bb[1]), t, font=f_title, fill=NAVY)
    d.rectangle([W // 2 - 210, 445, W // 2 + 210, 461], fill=ORANGE)
    items = [
        "181 Essential Kanji for JLPT N4",
        "Step-by-Step Stroke Order",
        "ON & KUN Readings + Meanings",
        "Example Words with Furigana",
        "Reading & Writing Quizzes + Key",
        "Print at Home — US Letter & A4",
    ]
    f_item = font(90)
    y = 560
    for it in items:
        d.ellipse([300, y + 8, 392, y + 100], fill=TEAL)
        d.line([322, y + 54, 340, y + 74], fill=WHITE, width=11)
        d.line([340, y + 74, 372, y + 30], fill=WHITE, width=11)
        d.text((450, y - 6), it, font=f_item, fill=INK)
        y += 218
    canvas.save(f"{OUT}/features.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    main_img(); print("main.png")
    chart_img(); print("chart.png")
    page_img(27, "practice.png"); print("practice.png")   # 明 practice, p.28 (1-based)
    page_img(35, "steps.png"); print("steps.png")          # 題 (18 strokes), p.36
    page_img(190, "quiz.png"); print("quiz.png")           # Quiz 1 - Word Reading, p.191
    features_img(); print("features.png")
    page_img(183, "sample1.png"); print("sample1.png")     # 犬 practice, p.184
    page_img(8, "sample2.png"); print("sample2.png")       # chart last page, p.9
    page_img(191, "sample3.png"); print("sample3.png")     # Quiz 2 - Word Reading, p.192

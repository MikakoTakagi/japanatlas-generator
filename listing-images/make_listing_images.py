#!/usr/bin/env python3
"""Etsy listing images for the Japanese Kana Workbook (2700x2025, 4:3)."""
import io
import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WB = "/home/hatch/workspace/goals/5-etsy-pdf/workbook"
OUT = "/home/hatch/workspace/goals/5-etsy-pdf/listing-images"
FONT_BOLD = f"{WB}/fonts/NotoSansJP-Bold.ttf"
FONT_REG = f"{WB}/fonts/NotoSansJP-Regular.ttf"

W, H = 2700, 2025
NAVY = (30, 58, 86)        # cover navy #1E3A56
NAVY_D = (23, 45, 68)
TEAL = (46, 125, 107)      # accent teal
ORANGE = (245, 166, 35)    # cover bottom line
CREAM = (247, 243, 236)
WHITE = (255, 255, 255)
INK = (38, 50, 66)

doc = pymupdf.open(f"{WB}/japanese-kana-workbook-v2.pdf")


def render_page(pno, height):
    """Render a PDF page (0-indexed) scaled to the given pixel height."""
    page = doc[pno]
    zoom = (height / page.rect.height) * 2  # render 2x, downscale for crispness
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
    """Largest bold font (<= start) whose pill fits within max_w."""
    size = start
    while size > 40:
        fnt = font(size)
        tw = draw.textbbox((0, 0), text, font=fnt)[2]
        if tw + pad_x * 2 <= max_w:
            return fnt
        size -= 4
    return font(40)


# ---------------------------------------------------------------- main.png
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
    # round "102 PAGES" badge
    r = 205
    bcx, bcy = rx + r + 10, 300
    d.ellipse([bcx - r, bcy - r, bcx + r, bcy + r], fill=ORANGE)
    f1 = font(118)
    t = "102"
    bb = d.textbbox((0, 0), t, font=f1)
    d.text((bcx - (bb[2] - bb[0]) / 2 - bb[0], bcy - 118 - bb[1]), t, font=f1, fill=NAVY_D)
    f2 = font(84)
    t = "PAGES"
    bb = d.textbbox((0, 0), t, font=f2)
    d.text((bcx - (bb[2] - bb[0]) / 2 - bb[0], bcy + 12 - bb[1]), t, font=f2, fill=NAVY_D)
    # two text pills, left-aligned stack, auto-fitted to the right column
    max_w = W - rx - 70
    y = 640
    _, h1 = pill(d, (rx, y), "Hiragana + Katakana", TEAL, WHITE,
                 fit_font(d, "Hiragana + Katakana", max_w))
    y += h1 + 70
    pill(d, (rx, y), "Stroke Order & Tracing", WHITE, NAVY,
         fit_font(d, "Stroke Order & Tracing", max_w))
    # small footer line
    d.text((rx + 6, H - 235), "Printable PDF Workbook", font=font(62), fill=(178, 198, 216))
    canvas.save(f"{OUT}/main.png")


# ---------------------------------------------------------------- chart.png
def chart_img():
    canvas = Image.new("RGB", (W, H), CREAM)
    gap = 46
    pw = (W - gap - 120) // 2
    ph = round(pw * 792 / 612)
    y = (H - ph) // 2
    for i, pno in enumerate((1, 49)):  # hiragana chart p2, katakana chart p50
        pg = render_page(pno, ph)
        x = 60 + i * (pw + gap)
        shadow(canvas, [x + 10, y + 14, x + pw + 10, y + ph + 14])
        canvas.paste(pg, (x, y))
    # center spine shading
    d = ImageDraw.Draw(canvas, "RGBA")
    cx = W // 2
    for off in range(26):
        a = int(46 * (1 - off / 26))
        d.line([cx - 23 + off, y, cx - 23 + off, y + ph], fill=(0, 0, 0, a))
        d.line([cx + 23 - off, y, cx + 23 - off, y + ph], fill=(0, 0, 0, a))
    canvas.convert("RGB").save(f"{OUT}/chart.png")


# ------------------------------------------------------- single page images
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


# ---------------------------------------------------------------- features.png
def features_img():
    canvas = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 26], fill=TEAL)
    d.rectangle([0, H - 26, W, H], fill=ORANGE)
    # white card
    card = [130, 130, W - 130, H - 130]
    d.rounded_rectangle(card, radius=42, fill=WHITE)
    f_title = font(150)
    t = "What's Inside"
    bb = d.textbbox((0, 0), t, font=f_title)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 218 - bb[1]), t, font=f_title, fill=NAVY)
    d.rectangle([W // 2 - 210, 445, W // 2 + 210, 461], fill=ORANGE)
    items = [
        "92 Kana Characters",
        "Stroke Order Guides",
        "Tracing & Practice Boxes",
        "Word Examples with Romaji & English",
        "Reading Quizzes + Answer Key",
        "Print at Home — A4 & US Letter",
    ]
    f_item = font(90)
    y = 560
    for it in items:
        # teal check circle
        d.ellipse([300, y + 8, 392, y + 100], fill=TEAL)
        d.line([322, y + 54, 340, y + 74], fill=WHITE, width=11)
        d.line([340, y + 74, 372, y + 30], fill=WHITE, width=11)
        d.text((450, y - 6), it, font=f_item, fill=INK)
        y += 218
    canvas.save(f"{OUT}/features.png")


if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    main_img(); print("main.png")
    chart_img(); print("chart.png")
    page_img(2, "practice.png"); print("practice.png")
    page_img(50, "katakana.png"); print("katakana.png")
    page_img(97, "quiz.png"); print("quiz.png")
    features_img(); print("features.png")

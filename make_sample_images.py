#!/usr/bin/env python3
"""Sample-page images (sample1-3.png) for the three JapanAtlas workbooks.

Same composition as the existing listing images' page_img(): the real PDF
page rendered onto a 2700x2025 navy canvas with teal/orange bars and a
soft shadow. Pages are deliberately different from both the listing
images and the listing videos, and spread across content types
(practice / list-or-explanation / quiz-or-review) per product.

Run: workbook/.venv/bin/python make_sample_images.py
"""
import io
import os

import pymupdf
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
WB = os.path.join(ROOT, "workbook")

W, H = 2700, 2025
NAVY = (30, 58, 86)        # #1E3A56, same as the listing-image scripts
TEAL = (46, 125, 107)
ORANGE = (245, 166, 35)

# (pdf, out_dir, [(1-based page, kind), ...])
JOBS = [
    ("japanese-kana-workbook-v3.pdf", "listing-images", [
        (49, "dakuten & handakuten explanation"),
        (67, "katakana practice - ti/chi"),
        (100, "Quiz 3 - Word Reading"),
    ]),
    ("japanese-kanji-n5-workbook-v3.pdf", "listing-images-kanji", [
        (84, "kanji practice - kuruma/car"),
        (6, "full list of 103 kanji (page 4 of the list)"),
        (113, "Quiz 4 - Kanji Writing"),
    ]),
    ("japanese-vocab-n5-workbook-v4.2.pdf", "listing-images-vocab", [
        (107, "Unit 15 - Verbs I word list"),
        (122, "Unit 16 Quiz"),
        (149, "Review Test - Units 16-20"),
    ]),
]


def render_page(doc, pno, height):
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


def page_img(doc, pno, out_path):
    canvas = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 22], fill=TEAL)
    d.rectangle([0, H - 22, W, H], fill=ORANGE)
    pg = render_page(doc, pno, H - 150)
    x = (W - pg.width) // 2
    y = 75
    shadow(canvas, [x + 12, y + 16, x + pg.width + 12, y + pg.height + 16])
    canvas.paste(pg, (x, y))
    canvas.save(out_path)


def main():
    for pdf_name, out_dir, pages in JOBS:
        doc = pymupdf.open(os.path.join(WB, pdf_name))
        out = os.path.join(ROOT, out_dir)
        for i, (pno, kind) in enumerate(pages, start=1):
            path = os.path.join(out, f"sample{i}.png")
            page_img(doc, pno - 1, path)
            print(f"{out_dir}/sample{i}.png  <-  {pdf_name} p.{pno} ({kind})")
        doc.close()


if __name__ == "__main__":
    main()

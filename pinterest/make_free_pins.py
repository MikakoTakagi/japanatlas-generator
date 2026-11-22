#!/usr/bin/env python3
"""Pinterest pins for the JapanAtlas free kana sample (lead magnet).

3 image pins, 1000x1500 PNG, in the make_pins.py design system
(navy / teal / orange, Noto Sans JP). Each pin shows the actual free
content itself - the hiragana chart, the katakana chart and the
stroke-order practice page, rendered from free-sample-kana.pdf -
so the pin is worth saving on its own.

Run: workbook/.venv/bin/python pinterest/make_free_pins.py
"""
import os
import sys

import pymupdf
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_pins import (
    NAVY, NAVY_D, TEAL, ORANGE, WHITE, MUTED,
    font, centered, pill, fit_headline, render_page, shadow,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "pinterest")
SAMPLE = os.path.join(ROOT, "free-sample-kana.pdf")

PW, PH = 1000, 1500
FOOTER = "JapanAtlas • Free Sample — Full Workbook on Etsy"

PINS = [
    dict(out="free-pin-hiragana.png", page=2,
         headline="FREE Hiragana Chart — All 46 Characters with Romaji",
         badge="FREE PRINTABLE PDF"),
    dict(out="free-pin-katakana.png", page=3,
         headline="FREE Katakana Chart — All 46 Characters with Romaji",
         badge="FREE PRINTABLE PDF"),
    dict(out="free-pin-practice.png", page=4,
         headline="Free Kana Practice Page — Stroke Order & Tracing",
         badge="FREE PRINTABLE WORKSHEET"),
]


def free_pin(spec, doc):
    canvas = Image.new("RGB", (PW, PH), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, PW, 14], fill=TEAL)
    d.rectangle([0, PH - 14, PW, PH], fill=ORANGE)

    fnt, lines = fit_headline(d, spec["headline"], 900, max_lines=3, start=72)
    lh = int(fnt.size * 1.22)
    y = 46
    for line in lines:
        centered(d, PW / 2, y, line, fnt, WHITE)
        y += lh
    y += 14
    y += pill(d, PW / 2, y, spec["badge"], ORANGE, NAVY_D, font(34)) + 24

    # fit the sample page into the space above the footer
    avail_h = (PH - 108) - y
    page_ratio = 792 / 612  # US Letter h/w
    page_w = min(880, int(avail_h / page_ratio))
    pg = render_page(doc, spec["page"], page_w)
    x = (PW - page_w) // 2
    shadow(canvas, [x + 10, y + 14, x + page_w + 10, y + pg.height + 14])
    canvas.paste(pg, (x, y))

    d = ImageDraw.Draw(canvas)
    centered(d, PW / 2, PH - 76, FOOTER, font(32), MUTED)
    canvas.save(os.path.join(OUT, spec["out"]))
    print("free pin:", spec["out"], f"(sample page {spec['page']}, img {page_w}x{pg.height})")


def main():
    doc = pymupdf.open(SAMPLE)
    for spec in PINS:
        free_pin(spec, doc)
    doc.close()


if __name__ == "__main__":
    main()

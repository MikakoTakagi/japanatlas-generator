#!/usr/bin/env python3
"""Free sample PDF for the JapanAtlas kana workbook (Etsy lead magnet).

5 pages, US Letter:
  p.1 cover (FREE SAMPLE)
  p.2 Hiragana chart   - the workbook's own chart page (v1 chart_page)
  p.3 Katakana chart   - same
  p.4 practice page あ  - the workbook's v3 KanjiVG practice page
  p.5 about the full workbook + Etsy shop URL + KanjiVG credit

Pages 2-4 reuse the workbook generators unchanged, so the sample is
pixel-faithful to the paid product; only the footer label is swapped
to the free-sample line on every page.

Run: workbook/.venv/bin/python workbook/make_free_sample.py
"""
import os

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas

import make_workbook_v1 as wb1
import make_workbook_v3 as wb3
from make_workbook_v1 import (
    HIRAGANA, KATAKANA, GRID_ROWS_H, GRID_ROWS_K,
    chart_page, wrap_text,
)

FREE_FOOTER = "Free sample © JapanAtlas — japanese learning workbooks on Etsy"
wb1.FOOTER_LABEL = FREE_FOOTER   # chart_page (v1) footer
wb3.FOOTER_LABEL = FREE_FOOTER   # practice_page (v3) footer

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
OUT = os.path.join(ROOT, "free-sample-kana.pdf")

W, H = letter
NAVY = HexColor("#1F3A5F")
TEAL = HexColor("#2E7D6B")
ACCENT = HexColor("#E8A13A")
DARK = HexColor("#222222")
MUTED = HexColor("#5A6E87")
LIGHT_BLUE = HexColor("#BCD3EA")
PALE = HexColor("#D7E3F2")


def centered(c, text, cx, y, font, size, color):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(cx, y, text)


def cover(c):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, H - 1.15 * inch, W, 0.10 * inch, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, 1.05 * inch, W, 0.10 * inch, stroke=0, fill=1)

    centered(c, "FREE SAMPLE", W / 2, H - 2.20 * inch, "NotoJPB", 40, ACCENT)
    centered(c, "Hiragana & Katakana", W / 2, H - 3.00 * inch, "NotoJPB", 31, white)
    centered(c, "Chart + Practice Pages", W / 2, H - 3.62 * inch, "NotoJPB", 31, white)
    centered(c, "ひらがな・カタカナ チャート", W / 2, H - 4.30 * inch, "NotoJP", 19, LIGHT_BLUE)
    centered(c, "あ ア", W / 2, H - 5.35 * inch, "NotoJP", 44, white)
    centered(c, "Full hiragana & katakana charts with romaji, plus a stroke-order practice page.",
             W / 2, H - 6.15 * inch, "NotoJP", 11.5, PALE)
    centered(c, "From the Hiragana & Katakana Workbook (102 pages) on Etsy",
             W / 2, H - 6.50 * inch, "NotoJPB", 12.5, white)
    centered(c, "JapanAtlas", W / 2, 1.45 * inch, "NotoJPB", 17, white)
    # footer (cover has no page number, same line as the other pages)
    c.setFont("NotoJP", 8)
    c.setFillColor(LIGHT_BLUE)
    c.drawString(0.6 * inch, 0.45 * inch, FREE_FOOTER)


def info_page(c, page_no):
    centered(c, "Inside the Full Workbook", W / 2, H - 1.05 * inch, "NotoJPB", 21, NAVY)
    left = 0.95 * inch
    max_w = W - 1.9 * inch
    y = H - 1.75 * inch
    c.setFont("NotoJP", 12)
    c.setFillColor(DARK)
    intro = ("Enjoyed this sample? The full Hiragana & Katakana Workbook gives every "
             "one of the 92 basic kana the same treatment as the あ page in this "
             "sample - step-by-step stroke order, tracing, writing practice and an "
             "example word for every character.")
    for ln in wrap_text(intro, "NotoJP", 12, max_w):
        c.drawString(left, y, ln)
        y -= 0.26 * inch
    y -= 0.22 * inch

    c.setFont("NotoJPB", 13.5)
    c.setFillColor(NAVY)
    c.drawString(left, y, "What you get in the full workbook")
    y -= 0.42 * inch
    bullets = [
        "102 printable pages (US Letter) - print as many times as you need",
        "All 92 basic kana: 46 hiragana + 46 katakana",
        "Step-by-step stroke order diagrams for every character",
        "Tracing rows and free writing practice on every page",
        "An example word with romaji and English meaning for every kana",
        "Dakuten and handakuten charts (が・ぱ and friends)",
        "Reading quizzes with a full answer key",
    ]
    for b in bullets:
        c.setFont("NotoJPB", 12)
        c.setFillColor(TEAL)
        c.drawString(left, y, "•")
        c.setFont("NotoJP", 12)
        c.setFillColor(DARK)
        for j, ln in enumerate(wrap_text(b, "NotoJP", 12, max_w - 0.3 * inch)):
            c.drawString(left + 0.28 * inch, y - j * 0.24 * inch, ln)
        y -= 0.24 * inch * max(1, len(wrap_text(b, "NotoJP", 12, max_w - 0.3 * inch))) + 0.13 * inch
    y -= 0.18 * inch

    c.setFont("NotoJPB", 13.5)
    c.setFillColor(NAVY)
    c.drawString(left, y, "Get the full workbook on Etsy")
    y -= 0.40 * inch
    c.setFont("NotoJPB", 14)
    c.setFillColor(TEAL)
    c.drawString(left, y, "https://www.etsy.com/shop/JapanAtlas")
    y -= 0.34 * inch
    c.setFont("NotoJP", 11)
    c.setFillColor(MUTED)
    for ln in wrap_text("JapanAtlas also makes a JLPT N5 Kanji Workbook, a JLPT N5 "
                        "Vocabulary Workbook and matching Anki flashcard decks - "
                        "find them all in the shop.", "NotoJP", 11, max_w):
        c.drawString(left, y, ln)
        y -= 0.22 * inch
    y -= 0.30 * inch
    c.setFont("NotoJP", 9)
    c.setFillColor(MUTED)
    for ln in wrap_text("Credits: stroke order diagrams based on KanjiVG data "
                        "(https://kanjivg.tagaini.net), licensed under CC BY-SA 3.0.",
                        "NotoJP", 9, max_w):
        c.drawString(left, y, ln)
        y -= 0.17 * inch
    wb1.footer(c, page_no)


def main():
    c = canvas.Canvas(OUT, pagesize=letter)
    c.setTitle("Free Sample - Hiragana & Katakana Chart + Practice Pages")
    c.setAuthor("JapanAtlas")

    cover(c)
    c.showPage()

    chart_page(c, 2, "Hiragana", HIRAGANA, GRID_ROWS_H, "ん",
               "ん (n) is a single sound on its own. It never starts a word.")
    c.showPage()

    chart_page(c, 3, "Katakana", KATAKANA, GRID_ROWS_K, "ン",
               "ン (n) is a single sound on its own. It never starts a word.")
    c.showPage()

    wb3.practice_page(c, HIRAGANA[0], 4)   # あ - a
    c.showPage()

    info_page(c, 5)
    c.showPage()

    c.save()
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()

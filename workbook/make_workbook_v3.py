#!/usr/bin/env python3
"""Japanese Hiragana & Katakana Writing Practice Workbook - v3 generator.
US Letter, print-ready layout. Fonts: Noto Sans JP (TTF).

v3 changes vs v2 (external review fixes, 2026-11-22):
- Four hiragana example words changed from loanwords to native Japanese
  words (data in make_workbook_v1.py): けむり (smoke), らくだ (camel),
  るす (being away from home), れいぞうこ (refrigerator).
- Dakuten page headings: "( dakuten )" / "( handakuten )" spacing fixed
  (also in make_workbook_v1.py).
Layout and all other content are identical to v2.

v2 changes vs v1:
- Every practice page now carries KanjiVG-based stroke-order step diagrams:
  a model box (full character in vector strokes + red stroke-start numbers),
  then one box per step showing strokes 1..k accumulated, with the newest
  stroke highlighted in orange. The v1 round-number badges are gone.
- The model, step diagrams and the trace row all draw the same KanjiVG
  glyph, so the shape the learner traces is exactly the shape whose stroke
  order is taught. (KanjiVG glyphs are handwritten-style, which is also the
  correct written form for kana such as さ and き.)
- Layout rebalanced to fit the step block: model 1.10in, step boxes 0.84in,
  trace x5 and free practice x10 at 0.80in, tighter section gaps. Word panel
  and the "Trace the word" row keep v1's contents and arrangement.
- Final credit page added for KanjiVG (CC BY-SA 3.0).
All other pages (cover, charts, dakuten, quizzes, answer key) are v1's,
and all kana data / stroke counts are v1's cross-checked tables. At build
time every KanjiVG SVG stroke count is asserted against the v1 table.
"""
import os
import re
import xml.etree.ElementTree as ET

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from svgpathtools import parse_path, Line, CubicBezier, QuadraticBezier, Arc

import make_workbook_v1 as _wb1
from make_workbook_v1 import (
    HIRAGANA, KATAKANA, GRID_ROWS_H, GRID_ROWS_K, DAKUTEN_H, DAKUTEN_K,
    WORD_QUIZ, QUIZ_H, QUIZ_K,
    cover, chart_page, dakuten_page, quiz_kana_page, quiz_word_page,
    answers_page, wrap_text,
)

# v1's page functions read FOOTER_LABEL from their own module globals;
# relabel them so reused pages also carry the v3 footer.
_wb1.FOOTER_LABEL = "Hiragana & Katakana Workbook v3"

BASE = os.path.dirname(os.path.abspath(__file__))
pdfmetrics.registerFont(TTFont("NotoJP", os.path.join(BASE, "fonts", "NotoSansJP-Regular.ttf")))
pdfmetrics.registerFont(TTFont("NotoJPB", os.path.join(BASE, "fonts", "NotoSansJP-Bold.ttf")))

W, H = letter  # 612 x 792

NAVY = HexColor("#1F3A5F")
TEAL = HexColor("#2E7D6B")
LIGHT_BG = HexColor("#F2F6FA")
GRID = HexColor("#9DB2C8")
GUIDE = HexColor("#C9D6E4")
TRACE = HexColor("#B9C9DA")
DARK = HexColor("#222222")
MUTED = HexColor("#5A6E87")
NEW_STROKE = HexColor("#D35400")   # newest stroke in the step diagrams
NUM_RED = HexColor("#C0392B")      # stroke numbers in the model box
FOOTER_LABEL = "Hiragana & Katakana Workbook v3"

SVG_NS = "{http://www.w3.org/2000/svg}"
VIEWBOX = 109.0           # KanjiVG canvas is 109 x 109
KVG_STROKE_WIDTH = 3.0    # stroke-width used inside the KanjiVG SVGs


# ---------------------------------------------------------------- KanjiVG IO
def load_kanjivg(ch):
    """Return (strokes, numbers) for one kana character.

    strokes: svgpathtools Paths in stroke order (by the -sN path-id suffix).
    numbers: (label, x, y) stroke-number anchors in SVG coordinates.
    """
    stem = format(ord(ch), "05x")
    path = os.path.join(BASE, "kanjivg", stem + ".svg")
    root = ET.parse(path).getroot()
    stroke_group = number_group = None
    for g in root.iter(SVG_NS + "g"):
        gid = g.get("id", "")
        if gid.startswith("kvg:StrokePaths"):
            stroke_group = g
        elif gid.startswith("kvg:StrokeNumbers"):
            number_group = g
    if stroke_group is None:
        raise ValueError(f"no StrokePaths group in {path}")
    raw = []
    for p in stroke_group.iter(SVG_NS + "path"):
        m = re.search(r"-s(\d+)$", p.get("id", ""))
        raw.append((int(m.group(1)) if m else len(raw) + 1, parse_path(p.get("d"))))
    raw.sort(key=lambda t: t[0])
    numbers = []
    if number_group is not None:
        for t in number_group.iter(SVG_NS + "text"):
            m = re.search(r"matrix\(1 0 0 1 ([\d.]+) ([\d.]+)\)", t.get("transform", ""))
            if m:
                numbers.append((t.text.strip(), float(m.group(1)), float(m.group(2))))
    return [p for _o, p in raw], numbers


KVG = {}
for _table in (HIRAGANA, KATAKANA):
    for _row in _table:
        _ch, _n = _row[0], _row[2]
        _strokes, _numbers = load_kanjivg(_ch)
        assert len(_strokes) == _n, (
            f"KanjiVG stroke count mismatch for {_ch}: svg={len(_strokes)} v1={_n}")
        KVG[_ch] = (_strokes, _numbers)
print(f"KanjiVG loaded: {len(KVG)} characters, all stroke counts match v1 data.")


# ------------------------------------------------------------------- drawing
def draw_stroke_path(c, path, x, y, s):
    """Append one KanjiVG stroke to a ReportLab path inside box (x, y, s)."""
    scale = s / VIEWBOX

    def tx(px):
        return x + px * scale

    def ty(py):
        return y + s - py * scale

    p = c.beginPath()
    start = path.start
    p.moveTo(tx(start.real), ty(start.imag))
    for seg in path:
        ex, ey = seg.end.real, seg.end.imag
        if isinstance(seg, Line):
            p.lineTo(tx(ex), ty(ey))
        elif isinstance(seg, CubicBezier):
            p.curveTo(tx(seg.control1.real), ty(seg.control1.imag),
                      tx(seg.control2.real), ty(seg.control2.imag),
                      tx(ex), ty(ey))
        elif isinstance(seg, QuadraticBezier):
            sx, sy = seg.start.real, seg.start.imag
            qx, qy = seg.control.real, seg.control.imag
            c1x, c1y = sx + 2.0 / 3.0 * (qx - sx), sy + 2.0 / 3.0 * (qy - sy)
            c2x, c2y = ex + 2.0 / 3.0 * (qx - ex), ey + 2.0 / 3.0 * (qy - ey)
            p.curveTo(tx(c1x), ty(c1y), tx(c2x), ty(c2y), tx(ex), ty(ey))
        elif isinstance(seg, Arc):
            for i in range(1, 13):
                pt = seg.point(i / 12)
                p.lineTo(tx(pt.real), ty(pt.imag))
        else:
            raise TypeError(f"unsupported segment type: {type(seg)}")
    return p


def draw_guides(c, x, y, s):
    c.saveState()
    c.setStrokeColor(GUIDE)
    c.setLineWidth(0.5)
    c.setDash(3, 3)
    c.line(x + s / 2, y, x + s / 2, y + s)
    c.line(x, y + s / 2, x + s, y + s / 2)
    c.restoreState()


def draw_box_frame(c, x, y, s):
    c.saveState()
    c.setStrokeColor(GRID)
    c.setLineWidth(0.9)
    c.rect(x, y, s, s)
    c.restoreState()
    draw_guides(c, x, y, s)


def draw_kana_strokes(c, strokes, x, y, s, upto=None, color=DARK, new_color=None):
    """Draw strokes[0:upto] inside box (x, y, s); last one in new_color if set."""
    if upto is None:
        upto = len(strokes)
    scale = s / VIEWBOX
    c.saveState()
    c.setLineCap(1)
    c.setLineJoin(1)
    c.setLineWidth(KVG_STROKE_WIDTH * scale)
    for i, st in enumerate(strokes[:upto]):
        col = new_color if (new_color is not None and i == upto - 1) else color
        c.setStrokeColor(col)
        c.drawPath(draw_stroke_path(c, st, x, y, s), stroke=1, fill=0)
    c.restoreState()


def draw_box_font(c, x, y, s, kana=None, kana_color=None, font_size=44):
    """Box with a Noto-font glyph (word panel / trace-the-word, as in v1)."""
    c.saveState()
    c.setStrokeColor(GRID)
    c.setLineWidth(0.9)
    c.rect(x, y, s, s)
    draw_guides(c, x, y, s)
    if kana:
        c.setFont("NotoJP", font_size)
        c.setFillColor(kana_color)
        c.drawCentredString(x + s / 2, y + s / 2 - font_size * 0.36, kana)
    c.restoreState()


def centered(c, text, cx, y, font, size, color):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(cx, y, text)


def footer(c, page_no):
    c.setFont("NotoJP", 8)
    c.setFillColor(HexColor("#7A8CA3"))
    c.drawString(0.6 * inch, 0.45 * inch, FOOTER_LABEL)
    c.drawRightString(W - 0.6 * inch, 0.45 * inch, str(page_no))


# --------------------------------------------------------------------- pages
def practice_page(c, d, page_no):
    kana, romaji, n_strokes, wk, wr, we, note = d
    strokes, numbers = KVG[kana]
    n = len(strokes)
    left = 0.75 * inch
    centered(c, f"{kana}   -   {romaji}", W / 2, H - 0.92 * inch, "NotoJPB", 22, NAVY)

    # --- model box (KanjiVG glyph + stroke-start numbers) ---
    box = 1.10 * inch
    bx = left
    by = H - 1.24 * inch - box          # top edge 1.24in below page top
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.rect(bx, by, box, box, stroke=0, fill=1)
    c.restoreState()
    draw_box_frame(c, bx, by, box)
    draw_kana_strokes(c, strokes, bx, by, box, color=NAVY)
    scale = box / VIEWBOX
    c.saveState()
    c.setFont("NotoJPB", 8)
    c.setFillColor(NUM_RED)
    for label, nx, ny in numbers:
        c.drawCentredString(bx + nx * scale, by + box - ny * scale - 2.5, label)
    c.restoreState()

    # text beside the model (badges replaced by the step diagrams below)
    tx = bx + box + 0.30 * inch
    ty = by + box - 0.24 * inch
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(tx, ty, "Stroke order")
    c.setFont("NotoJP", 10.5)
    c.setFillColor(MUTED)
    text_w = W - 0.75 * inch - tx
    lines = [
        f"{n} stroke{'s' if n > 1 else ''} - the red numbers on the model show "
        "where each stroke starts.",
        "Below, the character is built one stroke at a time.",
    ]
    ly = ty
    for ln in lines:
        for wln in wrap_text(ln, "NotoJP", 10.5, text_w):
            ly -= 0.24 * inch
            c.drawString(tx, ly, wln)
    ly -= 0.26 * inch
    c.setFillColor(NEW_STROKE)
    c.drawString(tx, ly, "The newest stroke is shown in orange.")

    # --- step-by-step diagrams ---
    s_step = 0.84 * inch
    gap_step = 0.42 * inch
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(left, by - 0.23 * inch, "Stroke order, step by step")
    yb = by - 0.37 * inch - s_step
    for k in range(1, n + 1):
        x = left + (k - 1) * (s_step + gap_step)
        draw_box_frame(c, x, yb, s_step)
        draw_kana_strokes(c, strokes, x, yb, s_step, upto=k,
                          color=DARK, new_color=NEW_STROKE)
        centered(c, f"Step {k}", x + s_step / 2, yb - 0.18 * inch, "NotoJP", 10, MUTED)
        if k < n:
            c.setFont("NotoJP", 14)
            c.setFillColor(MUTED)
            c.drawCentredString(x + s_step + gap_step / 2, yb + s_step / 2 - 5, ">")

    # --- trace row (5, KanjiVG glyph in trace colour) ---
    s = 0.80 * inch
    gap = (W - 1.5 * inch - 5 * s) / 4
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(left, yb - 0.38 * inch, "1. Trace the character")
    y1 = yb - 0.50 * inch - s
    for i in range(5):
        x = left + i * (s + gap)
        draw_box_frame(c, x, y1, s)
        draw_kana_strokes(c, strokes, x, y1, s, color=TRACE)

    # --- free practice (10 = 2 rows of 5) ---
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(left, y1 - 0.20 * inch, "2. Write it yourself")
    y2 = y1 - 0.32 * inch - s
    for row in range(2):
        yy = y2 - row * (s + 0.10 * inch)
        for i in range(5):
            draw_box_frame(c, left + i * (s + gap), yy, s)
    prac_bottom = y2 - (s + 0.10 * inch) - s

    # --- word example (unchanged from v1) ---
    word_h = 1.32 * inch if note else 1.00 * inch
    wy = prac_bottom - 0.14 * inch - word_h
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.roundRect(left, wy, W - 1.5 * inch, word_h, 8, stroke=0, fill=1)
    c.restoreState()
    c.setFont("NotoJPB", 11)
    c.setFillColor(TEAL)
    c.drawString(0.95 * inch, wy + word_h - 0.28 * inch, "Example word")
    c.setFont("NotoJP", 24)
    c.setFillColor(DARK)
    c.drawString(0.95 * inch, wy + word_h - 0.72 * inch, wk)
    wk_w = pdfmetrics.stringWidth(wk, "NotoJP", 24)
    c.setFont("NotoJP", 13)
    c.setFillColor(HexColor("#37485C"))
    c.drawString(0.95 * inch + wk_w + 0.25 * inch, wy + word_h - 0.68 * inch, f"{wr}  -  {we}")
    if note:
        c.setFont("NotoJP", 8.5)
        c.setFillColor(HexColor("#8A5A12"))
        note_lines = wrap_text(note, "NotoJP", 8.5, W - 1.9 * inch)
        for j, ln in enumerate(note_lines[:2]):
            c.drawString(0.95 * inch, wy + 0.34 * inch - j * 0.16 * inch, ln)

    # --- trace the word (unchanged from v1) ---
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(left, wy - 0.36 * inch, "3. Trace the word")
    ws = 0.55 * inch
    wy2 = wy - 0.48 * inch - ws
    chars = [ch for ch in wk if ch != " "]
    for i, ch in enumerate(chars):
        draw_box_font(c, left + i * (ws + 0.14 * inch), wy2, ws,
                      kana=ch, kana_color=TRACE, font_size=30)
    footer(c, page_no)


def credit_page(c, page_no):
    centered(c, "About the Stroke Order Diagrams", W / 2, H - 1.10 * inch, "NotoJPB", 19, NAVY)
    left = 0.9 * inch
    max_w = W - 1.8 * inch
    lines = [
        ("NotoJPB", 12, DARK, "Credits and license"),
        ("NotoJP", 11, DARK,
         "Stroke order diagrams based on KanjiVG data (https://kanjivg.tagaini.net), "
         "licensed under CC BY-SA 3.0"),
        ("NotoJP", 10.5, MUTED,
         "The step-by-step diagrams in this workbook are drawn from the KanjiVG "
         "stroke data: for every one of the 92 basic kana - all 46 hiragana and "
         "all 46 katakana - each character's strokes are reproduced in their "
         "documented order, one stroke at a time, so learners can see exactly "
         "how the character is built."),
        ("NotoJP", 10.5, MUTED,
         "KanjiVG is a vector graphics project by Ulrich Apel and contributors "
         "that describes the stroke order and structure of Japanese kanji and "
         "kana. Under the Creative Commons Attribution-ShareAlike 3.0 license, "
         "this attribution must accompany the diagrams wherever they are used."),
        ("NotoJP", 10.5, MUTED,
         "Thank you for learning with this workbook - and thank you to the "
         "KanjiVG project for making careful stroke-order data freely available."),
    ]
    y = H - 1.70 * inch
    for font, size, color, text in lines:
        for ln in wrap_text(text, font, size, max_w):
            c.setFont(font, size)
            c.setFillColor(color)
            c.drawString(left, y, ln)
            y -= size * 1.45
        y -= 10
    footer(c, page_no)


def main():
    out = os.path.join(BASE, "japanese-kana-workbook-v3.pdf")
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Japanese Hiragana & Katakana Writing Practice Workbook")
    c.setAuthor("Kana Workbook v3")
    page = 1
    cover(c)
    c.showPage()

    page += 1
    chart_page(c, page, "Hiragana", HIRAGANA, GRID_ROWS_H, "ん",
               "ん (n) is a single sound on its own. It never starts a word.")
    c.showPage()
    for d in HIRAGANA:
        page += 1
        practice_page(c, d, page)
        c.showPage()
    page += 1
    dakuten_page(c, page, "Hiragana", DAKUTEN_H, "ん")
    c.showPage()

    page += 1
    chart_page(c, page, "Katakana", KATAKANA, GRID_ROWS_K, "ン",
               "ン (n) is a single sound on its own. It never starts a word.")
    c.showPage()
    for d in KATAKANA:
        page += 1
        practice_page(c, d, page)
        c.showPage()
    page += 1
    dakuten_page(c, page, "Katakana", DAKUTEN_K, "ン")
    c.showPage()

    page += 1
    quiz_kana_page(c, page, 1, "Hiragana", QUIZ_H)
    c.showPage()
    page += 1
    quiz_kana_page(c, page, 2, "Katakana", QUIZ_K)
    c.showPage()
    page += 1
    quiz_word_page(c, page)
    c.showPage()
    page += 1
    answers_page(c, page)
    c.showPage()

    page += 1
    credit_page(c, page)
    c.showPage()
    c.save()
    print(f"written: {out}  pages={page}")


if __name__ == "__main__":
    main()

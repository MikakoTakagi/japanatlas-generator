#!/usr/bin/env python3
"""Stroke-order step-diagram prototype (KanjiVG based).

Builds stroke-order-sample.pdf: one page each for あ・き・さ・ふ・を with
  - a model box (full character + stroke numbers, drawn as vectors)
  - step-by-step diagrams: box k shows strokes 1..k, newest stroke in orange
  - a trace row (5 boxes, light character) and a free-practice row (5 boxes)
plus a final credit page for KanjiVG (CC BY-SA 3.0).

Stroke data: KanjiVG SVG files in ./kanjivg/ (109x109 viewBox).
Paths are parsed with svgpathtools and re-drawn with ReportLab path objects,
so the diagrams are true vector paths, not rasterised images.
Layout/design language follows make_workbook_v1.py (US Letter, Noto Sans JP,
NAVY/TEAL palette, dashed guide crosses).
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
FOOTER_LABEL = "Stroke Order Sample - KanjiVG prototype"

SVG_NS = "{http://www.w3.org/2000/svg}"
VIEWBOX = 109.0  # KanjiVG canvas is 109 x 109
KVG_STROKE_WIDTH = 3.0  # stroke-width used inside the KanjiVG SVGs

# char, romaji, expected stroke count (cross-checked against the SVG at runtime)
CHARS = [
    ("あ", "a", 3, "03042"),
    ("き", "ki", 4, "0304d"),
    ("さ", "sa", 3, "03055"),
    ("ふ", "fu", 4, "03075"),
    ("を", "wo", 3, "03092"),
]


# ---------------------------------------------------------------- KanjiVG IO
def load_kanjivg(code):
    """Return (strokes, numbers) for a KanjiVG file stem like '03042'.

    strokes: list of svgpathtools Path, in stroke order (sorted by the -sN
    suffix of each path id). numbers: list of (label, x, y) stroke-number
    anchor points in SVG coordinates.
    """
    path = os.path.join(BASE, "kanjivg", code + ".svg")
    root = ET.parse(path).getroot()

    stroke_group = None
    number_group = None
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
        pid = p.get("id", "")
        m = re.search(r"-s(\d+)$", pid)
        order = int(m.group(1)) if m else len(raw) + 1
        raw.append((order, parse_path(p.get("d"))))
    raw.sort(key=lambda t: t[0])
    strokes = [p for _o, p in raw]

    numbers = []
    if number_group is not None:
        for t in number_group.iter(SVG_NS + "text"):
            m = re.search(r"matrix\(1 0 0 1 ([\d.]+) ([\d.]+)\)", t.get("transform", ""))
            if m:
                numbers.append((t.text.strip(), float(m.group(1)), float(m.group(2))))
    return strokes, numbers


# ------------------------------------------------------------------- drawing
def draw_stroke_path(c, path, x, y, s):
    """Append one KanjiVG stroke (svgpathtools Path) to a ReportLab path.

    (x, y) is the box's bottom-left corner in PDF points, s its side length.
    SVG y-axis (down) is flipped into PDF y-axis (up).
    """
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
            steps = 12
            for i in range(1, steps + 1):
                pt = seg.point(i / steps)
                p.lineTo(tx(pt.real), ty(pt.imag))
        else:  # pragma: no cover - unexpected segment type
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


def draw_kana_in_box(c, strokes, x, y, s, upto=None, color=DARK, new_color=None):
    """Draw strokes[0:upto] of a character inside box (x, y, s).

    If new_color is given, the last drawn stroke uses it (step diagrams).
    """
    if upto is None:
        upto = len(strokes)
    scale = s / VIEWBOX
    c.saveState()
    c.setLineCap(1)   # round cap
    c.setLineJoin(1)  # round join
    c.setLineWidth(KVG_STROKE_WIDTH * scale)
    for i, st in enumerate(strokes[:upto]):
        col = color
        if new_color is not None and i == upto - 1:
            col = new_color
        c.setStrokeColor(col)
        c.drawPath(draw_stroke_path(c, st, x, y, s), stroke=1, fill=0)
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
def char_page(c, kana, romaji, strokes, numbers, page_no):
    n = len(strokes)
    centered(c, f"{kana}   -   {romaji}", W / 2, H - 0.92 * inch, "NotoJPB", 22, NAVY)

    # --- model box (full character + stroke numbers) ---
    box = 1.60 * inch
    bx = 0.75 * inch
    by = H - 3.00 * inch
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.rect(bx, by, box, box, stroke=0, fill=1)
    c.restoreState()
    draw_box_frame(c, bx, by, box)
    draw_kana_in_box(c, strokes, bx, by, box, color=NAVY)
    scale = box / VIEWBOX
    c.saveState()
    c.setFont("NotoJPB", 9)
    c.setFillColor(NUM_RED)
    for label, nx, ny in numbers:
        c.drawCentredString(bx + nx * scale, by + box - ny * scale - 3, label)
    c.restoreState()

    # text beside the model
    tx = bx + box + 0.30 * inch
    ty = by + box - 0.28 * inch
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(tx, ty, "Stroke order")
    c.setFont("NotoJP", 10.5)
    c.setFillColor(MUTED)
    c.drawString(tx, ty - 0.24 * inch,
                 f"{n} stroke{'s' if n > 1 else ''} - the red numbers show where each stroke starts.")
    c.drawString(tx, ty - 0.48 * inch,
                 "Below, one stroke is added at a time.")
    c.setFillColor(NEW_STROKE)
    c.drawString(tx, ty - 0.72 * inch, "The newest stroke is shown in orange.")

    # --- step-by-step diagrams ---
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, 540, "Stroke order, step by step")
    s = 1.10 * inch
    gap = 0.47 * inch
    top = 528
    yb = top - s
    for k in range(1, n + 1):
        x = 0.75 * inch + (k - 1) * (s + gap)
        draw_box_frame(c, x, yb, s)
        draw_kana_in_box(c, strokes, x, yb, s, upto=k, color=DARK, new_color=NEW_STROKE)
        centered(c, f"Step {k}", x + s / 2, yb - 0.22 * inch, "NotoJP", 10, MUTED)
        if k < n:
            c.setFont("NotoJP", 14)
            c.setFillColor(MUTED)
            c.drawCentredString(x + s + gap / 2, yb + s / 2 - 5, ">")

    # --- trace row (5) ---
    s2 = 1.00 * inch
    gap2 = (W - 1.5 * inch - 5 * s2) / 4
    y1 = 312  # bottom of trace boxes
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, y1 + s2 + 0.16 * inch, "1. Trace the character")
    for i in range(5):
        x = 0.75 * inch + i * (s2 + gap2)
        draw_box_frame(c, x, y1, s2)
        draw_kana_in_box(c, strokes, x, y1, s2, color=TRACE)

    # --- free practice row (5) ---
    y2 = 168
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, y2 + s2 + 0.16 * inch, "2. Write it yourself")
    for i in range(5):
        x = 0.75 * inch + i * (s2 + gap2)
        draw_box_frame(c, x, y2, s2)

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
         "The step-by-step diagrams in this sample are drawn from the KanjiVG stroke "
         "data: each character's strokes are reproduced in their documented order, "
         "one stroke at a time, so learners can see exactly how the character is built."),
        ("NotoJP", 10.5, MUTED,
         "KanjiVG is a vector graphics project by Ulrich Apel and contributors that "
         "describes the stroke order and structure of Japanese kanji and kana. "
         "Under the Creative Commons Attribution-ShareAlike 3.0 license, this "
         "attribution must accompany the diagrams wherever they are used."),
        ("NotoJP", 10.5, MUTED,
         "Sample characters in this prototype: あ (a), き (ki), さ (sa), ふ (fu), を (wo)."),
    ]
    y = H - 1.70 * inch
    for font, size, color, text in lines:
        # simple word wrap
        words, cur, wrapped = text.split(), "", []
        for w_ in words:
            trial = (cur + " " + w_).strip()
            if pdfmetrics.stringWidth(trial, font, size) > max_w and cur:
                wrapped.append(cur)
                cur = w_
            else:
                cur = trial
        if cur:
            wrapped.append(cur)
        for ln in wrapped:
            c.setFont(font, size)
            c.setFillColor(color)
            c.drawString(left, y, ln)
            y -= size * 1.45
        y -= 10
    footer(c, page_no)


def main():
    out = os.path.join(BASE, "stroke-order-sample.pdf")
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Stroke Order Sample - KanjiVG prototype")
    c.setAuthor("Kana Workbook prototype")
    page = 0
    for kana, romaji, expected, code in CHARS:
        strokes, numbers = load_kanjivg(code)
        status = "OK" if len(strokes) == expected else "MISMATCH"
        print(f"{kana} ({code}): strokes={len(strokes)} expected={expected} [{status}], "
              f"number labels={len(numbers)}")
        page += 1
        char_page(c, kana, romaji, strokes, numbers, page)
        c.showPage()
    page += 1
    credit_page(c, page)
    c.showPage()
    c.save()
    print(f"written: {out}  pages={page}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Japanese Hiragana Writing Practice Workbook - v0 draft generator.
US Letter, print-ready layout. Fonts: Noto Sans CJK JP (official Noto distribution).
Stroke counts cross-checked against KanjiVG-based references.
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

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
ACCENT = HexColor("#E8A13A")

# kana, romaji, strokes, word_kana, word_romaji, word_english, note(or None)
DATA = [
    ("あ", "a", 3, "あめ", "ame", "rain", None),
    ("い", "i", 2, "いぬ", "inu", "dog", None),
    ("う", "u", 2, "うみ", "umi", "sea", None),
    ("え", "e", 2, "えき", "eki", "station", None),
    ("お", "o", 3, "おかね", "okane", "money", None),
    ("か", "ka", 3, "かぜ", "kaze", "wind", None),
    ("き", "ki", 4, "きのこ", "kinoko", "mushroom", None),
    ("く", "ku", 1, "くも", "kumo", "cloud", None),
    ("け", "ke", 3, "けーき", "keeki", "cake", None),
    ("こ", "ko", 2, "こねこ", "koneko", "kitten", None),
    ("さ", "sa", 3, "さくら", "sakura", "cherry blossom", None),
    ("し", "shi", 1, "しか", "shika", "deer", None),
    ("す", "su", 2, "すいか", "suika", "watermelon", None),
    ("せ", "se", 3, "せんせい", "sensei", "teacher", None),
    ("そ", "so", 1, "そら", "sora", "sky", None),
    ("た", "ta", 4, "たまご", "tamago", "egg", None),
    ("ち", "chi", 2, "ちず", "chizu", "map", None),
    ("つ", "tsu", 1, "つき", "tsuki", "moon", None),
    ("て", "te", 1, "てがみ", "tegami", "letter", None),
    ("と", "to", 2, "とり", "tori", "bird", None),
    ("な", "na", 4, "なつ", "natsu", "summer", None),
    ("に", "ni", 3, "にじ", "niji", "rainbow", None),
    ("ぬ", "nu", 2, "ぬの", "nuno", "cloth", None),
    ("ね", "ne", 2, "ねこ", "neko", "cat", None),
    ("の", "no", 1, "のり", "nori", "seaweed", None),
    ("は", "ha", 3, "はな", "hana", "flower", None),
    ("ひ", "hi", 1, "ひる", "hiru", "midday", None),
    ("ふ", "fu", 4, "ふね", "fune", "boat", None),
    ("へ", "he", 1, "へや", "heya", "room", None),
    ("ほ", "ho", 4, "ほし", "hoshi", "star", None),
    ("ま", "ma", 3, "まち", "machi", "town", None),
    ("み", "mi", 2, "みず", "mizu", "water", None),
    ("む", "mu", 3, "むし", "mushi", "insect", None),
    ("め", "me", 2, "めがね", "megane", "glasses", None),
    ("も", "mo", 3, "もも", "momo", "peach", None),
    ("や", "ya", 3, "やま", "yama", "mountain", None),
    ("ゆ", "yu", 2, "ゆき", "yuki", "snow", None),
    ("よ", "yo", 2, "よる", "yoru", "night", None),
    ("ら", "ra", 2, "らいおん", "raion", "lion", None),
    ("り", "ri", 2, "りんご", "ringo", "apple", None),
    ("る", "ru", 1, "るーる", "ruuru", "rule", None),
    ("れ", "re", 2, "れもん", "remon", "lemon", None),
    ("ろ", "ro", 1, "ろうそく", "rousoku", "candle", None),
    ("わ", "wa", 2, "わに", "wani", "crocodile", None),
    ("を", "wo", 3, "ほんを よむ", "hon wo yomu", "to read a book", "を is a particle that marks the object of a verb. It does not start words, so here is a phrase that uses it."),
    ("ん", "n", 1, "ほん", "hon", "book", "ん never starts a word. It appears in the middle or at the end of a word, as in this example."),
]
BY_KANA = {d[0]: d for d in DATA}

# gojuon grid rows: list of 5 cells (kana or None)
GRID_ROWS = [
    ["あ", "い", "う", "え", "お"],
    ["か", "き", "く", "け", "こ"],
    ["さ", "し", "す", "せ", "そ"],
    ["た", "ち", "つ", "て", "と"],
    ["な", "に", "ぬ", "ね", "の"],
    ["は", "ひ", "ふ", "へ", "ほ"],
    ["ま", "み", "む", "め", "も"],
    ["や", None, "ゆ", None, "よ"],
    ["ら", "り", "る", "れ", "ろ"],
    ["わ", None, None, None, "を"],
]

DAKUTEN = [
    ("g", [("が", "ga"), ("ぎ", "gi"), ("ぐ", "gu"), ("げ", "ge"), ("ご", "go")]),
    ("z", [("ざ", "za"), ("じ", "ji"), ("ず", "zu"), ("ぜ", "ze"), ("ぞ", "zo")]),
    ("d", [("だ", "da"), ("ぢ", "ji"), ("づ", "zu"), ("で", "de"), ("ど", "do")]),
    ("b", [("ば", "ba"), ("び", "bi"), ("ぶ", "bu"), ("べ", "be"), ("ぼ", "bo")]),
    ("p", [("ぱ", "pa"), ("ぴ", "pi"), ("ぷ", "pu"), ("ぺ", "pe"), ("ぽ", "po")]),
]


def centered(c, text, cx, y, font, size, color):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(cx, y, text)


def draw_guides(c, x, y, s):
    """dashed center guides inside a box whose lower-left is (x,y), size s"""
    c.saveState()
    c.setStrokeColor(GUIDE)
    c.setLineWidth(0.5)
    c.setDash(3, 3)
    c.line(x + s / 2, y, x + s / 2, y + s)
    c.line(x, y + s / 2, x + s, y + s / 2)
    c.restoreState()


def draw_box(c, x, y, s, kana=None, kana_color=None, font_size=44):
    c.saveState()
    c.setStrokeColor(GRID)
    c.setLineWidth(0.9)
    c.rect(x, y, s, s)
    draw_guides(c, x, y, s)
    if kana:
        c.setFont("NotoJP", font_size)
        c.setFillColor(kana_color)
        # baseline so the glyph sits optically centered in the box
        c.drawCentredString(x + s / 2, y + s / 2 - font_size * 0.36, kana)
    c.restoreState()


def footer(c, page_no, total_label="Hiragana Workbook v0"):
    c.setFont("NotoJP", 8)
    c.setFillColor(HexColor("#7A8CA3"))
    c.drawString(0.6 * inch, 0.45 * inch, total_label)
    c.drawRightString(W - 0.6 * inch, 0.45 * inch, str(page_no))


def cover(c):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, H - 1.15 * inch, W, 0.10 * inch, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, 1.05 * inch, W, 0.10 * inch, stroke=0, fill=1)
    centered(c, "Japanese Hiragana", W / 2, H - 2.5 * inch, "NotoJPB", 37, white)
    centered(c, "Writing Practice", W / 2, H - 3.15 * inch, "NotoJPB", 37, white)
    centered(c, "Workbook", W / 2, H - 3.80 * inch, "NotoJPB", 37, white)
    centered(c, "ひらがな れんしゅう", W / 2, H - 4.45 * inch, "NotoJP", 20, HexColor("#BCD3EA"))
    # decorative kana strip
    strip = "あ い う え お か き く け こ"
    centered(c, strip, W / 2, H - 5.35 * inch, "NotoJP", 24, white)
    centered(c, "Trace, copy, and master all 46 basic hiragana.", W / 2, H - 6.15 * inch, "NotoJP", 13, HexColor("#D7E3F2"))
    centered(c, "Stroke order  -  Tracing guides  -  Example words", W / 2, H - 6.45 * inch, "NotoJP", 11, HexColor("#9FB8D4"))
    centered(c, "Name: ________________________________", W / 2, 1.55 * inch, "NotoJP", 12, white)


def chart_page(c, page_no):
    centered(c, "Hiragana Chart - The 46 Basic Sounds", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    centered(c, "Read each row left to right: a - i - u - e - o", W / 2, H - 1.22 * inch, "NotoJP", 10.5, HexColor("#5A6E87"))
    left = 0.75 * inch
    top = H - 1.55 * inch
    col_w = (W - 1.5 * inch) / 5
    row_h = 0.565 * inch
    for r, row in enumerate(GRID_ROWS):
        y_top = top - r * row_h
        for col, kana in enumerate(row):
            if kana is None:
                continue
            d = BY_KANA[kana]
            x = left + col * col_w
            c.saveState()
            c.setStrokeColor(GUIDE)
            c.setLineWidth(0.6)
            c.rect(x + 3, y_top - row_h + 4, col_w - 6, row_h - 6)
            c.restoreState()
            centered(c, kana, x + col_w / 2, y_top - 0.40 * inch, "NotoJP", 21, DARK)
            centered(c, d[1], x + col_w / 2, y_top - 0.545 * inch, "NotoJP", 9, HexColor("#5A6E87"))
    y_n = top - 10 * row_h - 0.28 * inch
    d = BY_KANA["ん"]
    c.saveState()
    c.setStrokeColor(GUIDE)
    c.setLineWidth(0.6)
    c.rect(left + 3, y_n - 0.42 * inch, col_w - 6, row_h - 6)
    c.restoreState()
    centered(c, "ん", left + col_w / 2, y_n - 0.24 * inch, "NotoJP", 21, DARK)
    centered(c, "n", left + col_w / 2, y_n - 0.385 * inch, "NotoJP", 9, HexColor("#5A6E87"))
    c.setFont("NotoJP", 10)
    c.setFillColor(HexColor("#5A6E87"))
    c.drawString(left + col_w + 0.15 * inch, y_n - 0.30 * inch, "ん (n) is a single sound on its own. It never starts a word.")
    footer(c, page_no)


def practice_page(c, d, page_no):
    kana, romaji, strokes, wk, wr, we, note = d
    centered(c, f"{kana}   -   {romaji}", W / 2, H - 0.92 * inch, "NotoJPB", 22, NAVY)

    # --- model box ---
    box = 1.55 * inch
    bx = 0.75 * inch
    by = H - 2.95 * inch
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.rect(bx, by, box, box, stroke=0, fill=1)
    c.restoreState()
    draw_box(c, bx, by, box, kana=kana, kana_color=NAVY, font_size=86)

    # stroke-order badges beside the model
    tx = bx + box + 0.30 * inch
    ty = by + box - 0.28 * inch
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(tx, ty, "Stroke order")
    c.setFont("NotoJP", 10.5)
    c.setFillColor(HexColor("#5A6E87"))
    c.drawString(tx, ty - 0.24 * inch, f"{strokes} stroke{'s' if strokes > 1 else ''} - follow the numbers:")
    r = 0.14 * inch
    cx = tx + r
    cy = ty - 0.62 * inch
    for i in range(1, strokes + 1):
        c.saveState()
        c.setFillColor(TEAL)
        c.circle(cx, cy, r, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("NotoJPB", 11)
        c.drawCentredString(cx, cy - 3.8, str(i))
        c.restoreState()
        if i < strokes:
            c.setFont("NotoJP", 11)
            c.setFillColor(HexColor("#5A6E87"))
            c.drawCentredString(cx + r + 0.11 * inch, cy - 3.8, ">")
        cx += (2 * r + 0.22 * inch)
    c.setFont("NotoJP", 10.5)
    c.setFillColor(HexColor("#5A6E87"))
    c.drawString(tx, cy - 0.52 * inch, "Write from top to bottom, left to right.")
    c.drawString(tx, cy - 0.74 * inch, "Say the sound out loud as you write.")

    # --- trace row (5) ---
    s = 0.88 * inch
    gap = (W - 1.5 * inch - 5 * s) / 4
    y1 = by - 0.62 * inch - s
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, y1 + s + 0.16 * inch, "1. Trace the character")
    for i in range(5):
        draw_box(c, 0.75 * inch + i * (s + gap), y1, s, kana=kana, kana_color=TRACE, font_size=48)

    # --- free practice (10 = 2 rows of 5) ---
    y2 = y1 - 0.60 * inch - s
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, y2 + s + 0.16 * inch, "2. Write it yourself")
    for row in range(2):
        yy = y2 - row * (s + 0.18 * inch)
        for i in range(5):
            draw_box(c, 0.75 * inch + i * (s + gap), yy, s)

    # --- word example ---
    wy = y2 - (s + 0.18 * inch) - 1.18 * inch
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.roundRect(0.75 * inch, wy, W - 1.5 * inch, 0.98 * inch, 8, stroke=0, fill=1)
    c.restoreState()
    c.setFont("NotoJPB", 11)
    c.setFillColor(TEAL)
    c.drawString(0.95 * inch, wy + 0.68 * inch, "Example word")
    c.setFont("NotoJP", 24)
    c.setFillColor(DARK)
    c.drawString(0.95 * inch, wy + 0.26 * inch, wk)
    wk_w = pdfmetrics.stringWidth(wk, "NotoJP", 24)
    c.setFont("NotoJP", 13)
    c.setFillColor(HexColor("#37485C"))
    c.drawString(0.95 * inch + wk_w + 0.25 * inch, wy + 0.30 * inch, f"{wr}  -  {we}")
    if note:
        c.setFont("NotoJP", 9)
        c.setFillColor(HexColor("#8A5A12"))
        # simple wrap at ~95 chars
        words, lines, cur = note.split(), [], ""
        for w_ in words:
            if len(cur) + len(w_) + 1 > 100:
                lines.append(cur)
                cur = w_
            else:
                cur = (cur + " " + w_).strip()
        if cur:
            lines.append(cur)
        for j, ln in enumerate(lines[:2]):
            c.drawString(0.75 * inch, wy - 0.22 * inch - j * 0.17 * inch, ln)
    footer(c, page_no)


def dakuten_page(c, page_no):
    centered(c, "Voiced Sounds - Dakuten and Handakuten", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    c.setFont("NotoJP", 11)
    c.setFillColor(HexColor("#37485C"))
    lines = [
        "Adding two small strokes ( dakuten ) to k, s, t and h sounds makes them voiced: g, z, d, b.",
        "Adding a small circle ( handakuten ) to h sounds makes the p sounds.",
        "Readings only on this page - use the same writing practice as the basic characters.",
    ]
    for i, ln in enumerate(lines):
        centered(c, ln, W / 2, H - 1.30 * inch - i * 0.22 * inch, "NotoJP", 11, HexColor("#37485C"))
    left = 0.75 * inch
    top = H - 2.15 * inch
    col_w = (W - 1.5 * inch) / 5
    row_h = 0.78 * inch
    for r, (label, cells) in enumerate(DAKUTEN):
        y_top = top - r * row_h
        for col, (kana, romaji) in enumerate(cells):
            x = left + col * col_w
            c.saveState()
            c.setStrokeColor(GUIDE)
            c.setLineWidth(0.6)
            c.rect(x + 3, y_top - row_h + 5, col_w - 6, row_h - 8)
            c.restoreState()
            centered(c, kana, x + col_w / 2, y_top - 0.50 * inch, "NotoJP", 24, DARK)
            centered(c, romaji, x + col_w / 2, y_top - 0.68 * inch, "NotoJP", 9.5, HexColor("#5A6E87"))
    y_end = top - 5 * row_h - 0.35 * inch
    c.setFont("NotoJP", 11)
    c.setFillColor(HexColor("#37485C"))
    c.drawString(left, y_end, "Tip:  ji and zu each have two spellings. じ / ず are the common ones;")
    c.drawString(left, y_end - 0.22 * inch, "ぢ / づ appear in a smaller set of words.")
    centered(c, "Great work - you can now read every basic hiragana sound!", W / 2, y_end - 0.75 * inch, "NotoJPB", 13, TEAL)
    footer(c, page_no)


def main():
    out = os.path.join(BASE, "hiragana-workbook-v0.pdf")
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Japanese Hiragana Writing Practice Workbook")
    c.setAuthor("Hiragana Workbook v0 (draft)")
    page = 1
    cover(c)
    c.showPage()
    page += 1
    chart_page(c, page)
    c.showPage()
    for d in DATA:
        page += 1
        practice_page(c, d, page)
        c.showPage()
    page += 1
    dakuten_page(c, page)
    c.showPage()
    c.save()
    print(f"written: {out}  pages={page}")


if __name__ == "__main__":
    main()

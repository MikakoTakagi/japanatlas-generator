"""JLPT N4 Kanji Workbook - v3 generator (US Letter, print-ready).

v3 (2026-11-22): the remaining fixes from the ChatGPT + Claude
re-check of v2 - noun glosses for 退院・運転, 農民 singular, example
replacements for 急 (bare kanji -> 急ぐ) and 冬 （冬期 -> 冬休み),
and four writing-quiz prompt corrections （室・屋・族・界）. Quiz
contents stay frozen from v1's selection; data fixes live in
build_kanji_data_n4.py.

v2 (2026-11-22): external-review fixes (ChatGPT + Claude) on top of v1.
Quiz contents are frozen from v1's selection (see below) so the fixes
could be applied item by item; the step-diagram / "1. Trace the kanji"
spacing is widened (v1 measured a 0.6pt gap); PDF Author/Creator are
set to JapanAtlas. Data fixes live in build_kanji_data_n4.py.

181 kanji: the classic former-JLPT-Level-3 set (the KANJIDIC2 jlpt=3
tag set, ordered by newspaper frequency) - the kanji learners add at
N4 beyond the 103 of N5. Cross-checked 2026-11-22: identical set and
order to the 181-kanji N4 list at nihongokanji.com (old JLPT Test
Content Specifications). JLPT publishes no official list. Stroke-order
step diagrams are drawn from KanjiVG data, reusing the kana workbook
v2 drawing code. Data built by build_kanji_data_n4.py (KANJIDIC2
readings/meanings with frequency-based KUN curation, OpenJLPT /
JMdict examples). Layout code carried over from the N5 v4 generator.
"""
import os
import random

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import make_workbook_v1 as wb1
from make_workbook_v1 import wrap_text
import make_workbook_v2 as wb2
from make_workbook_v2 import (
    load_kanjivg, draw_box_frame, draw_kana_strokes, draw_box_font,
)
from kanji_data_n4 import KANJI

BASE = os.path.dirname(os.path.abspath(__file__))
pdfmetrics.registerFont(TTFont("NotoJP", os.path.join(BASE, "fonts", "NotoSansJP-Regular.ttf")))
pdfmetrics.registerFont(TTFont("NotoJPB", os.path.join(BASE, "fonts", "NotoSansJP-Bold.ttf")))

W, H = letter
NAVY = HexColor("#1F3A5F")
TEAL = HexColor("#2E7D6B")
LIGHT_BG = HexColor("#F2F6FA")
GRID = HexColor("#9DB2C8")
GUIDE = HexColor("#C9D6E4")
TRACE = HexColor("#B9C9DA")
DARK = HexColor("#222222")
MUTED = HexColor("#5A6E87")
ACCENT = HexColor("#E8A13A")
NEW_STROKE = HexColor("#D35400")
NUM_RED = HexColor("#C0392B")
FOOTER_LABEL = "JLPT N4 Kanji Workbook v3"
LEFT = 0.75 * inch
CW = W - 1.5 * inch  # content width

KVG = {}
for k in KANJI:
    strokes, numbers = load_kanjivg(k["char"])
    assert len(strokes) == k["strokes"], (k["char"], len(strokes), k["strokes"])
    KVG[k["char"]] = (strokes, numbers)
print(f"KanjiVG loaded: {len(KVG)} kanji, all stroke counts match.")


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
def cover(c):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, H - 1.15 * inch, W, 0.10 * inch, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, 1.05 * inch, W, 0.10 * inch, stroke=0, fill=1)
    centered(c, "Japanese Kanji Workbook", W / 2, H - 2.35 * inch, "NotoJPB", 33, white)
    centered(c, "JLPT N4 - 181 Essential Kanji", W / 2, H - 3.02 * inch, "NotoJPB", 25, HexColor("#BCD3EA"))
    centered(c, "かんじ れんしゅう", W / 2, H - 3.72 * inch, "NotoJP", 19, HexColor("#BCD3EA"))
    centered(c, "同 事 自 民 発 者", W / 2, H - 4.70 * inch, "NotoJP", 30, white)
    centered(c, "地 合 市 業 方 回", W / 2, H - 5.32 * inch, "NotoJP", 30, HexColor("#BCD3EA"))
    centered(c, "Trace, copy, and master the 181 kanji that take you beyond the basics.", W / 2, H - 6.12 * inch, "NotoJP", 12.5, HexColor("#D7E3F2"))
    centered(c, "Stroke order  -  Readings & meanings  -  Example words  -  Quizzes", W / 2, H - 6.44 * inch, "NotoJP", 11, HexColor("#9FB8D4"))
    centered(c, "Name: ________________________________", W / 2, 1.55 * inch, "NotoJP", 12, white)


def howto_page(c, page_no):
    centered(c, "How to Use This Workbook", W / 2, H - 1.0 * inch, "NotoJPB", 20, NAVY)
    left = 0.9 * inch
    max_w = W - 1.8 * inch
    blocks = [
        ("NotoJPB", 12.5, TEAL, "What is inside"),
        ("NotoJP", 11, DARK,
         "One page for each of the 181 kanji: a large model with stroke numbers, "
         "a step-by-step stroke order diagram, the ON and KUN readings, the "
         "English meanings, two example words with furigana, and plenty of "
         "tracing and writing practice."),
        ("NotoJPB", 12.5, TEAL, "ON and KUN readings"),
        ("NotoJP", 11, DARK,
         "Most kanji have two kinds of readings. ON readings (shown in katakana) "
         "come from Chinese and are used mainly in compound words, like でんしゃ "
         "(電車, train). KUN readings (shown in hiragana) are native Japanese and "
         "are used when the kanji stands alone or with hiragana endings, like "
         "たべる (食べる, to eat)."),
        ("NotoJPB", 12.5, TEAL, "How to practice"),
        ("NotoJP", 11, DARK,
         "1. Look at the model and say the readings out loud.  "
         "2. Follow the step-by-step diagrams - the newest stroke is orange.  "
         "3. Trace the light characters, then write the kanji from memory in "
         "the empty boxes.  4. Read the two example words, then trace the word.  "
         "5. After every set of pages, try the quizzes at the back."),
        ("NotoJPB", 12.5, TEAL, "About the N4 kanji list"),
        ("NotoJP", 11, DARK,
         "The JLPT does not publish an official kanji list. The 181 kanji in "
         "this book are the classic N4 set - the kanji of the former JLPT "
         "Level 3, beyond the 103 kanji of N5 - following the community JLPT "
         "lists that trace back to the old test specifications (the same "
         "tradition as the lists by Jonathan Waller, tanos.co.uk)."),
    ]
    y = H - 1.55 * inch
    for font, size, color, text in blocks:
        for ln in wrap_text(text, font, size, max_w):
            c.setFont(font, size)
            c.setFillColor(color)
            c.drawString(left, y, ln)
            y -= size * 1.5
        y -= 12
    footer(c, page_no)


def draw_cell(c, text, x, y_base, max_w):
    """Draw one chart cell, shrinking the font (10 -> 5.5pt) until the full
    text fits max_w. N4: the longest KUN strings (e.g. 広) need 6.5pt;
    v2: 明's five-reading KUN string needs 5.5pt. The ellipsis path is
    only a safeguard and the verifier fails if any cell truncates."""
    size = 10.0
    while size > 5.5 and pdfmetrics.stringWidth(text, "NotoJP", size) > max_w:
        size -= 0.5
    if pdfmetrics.stringWidth(text, "NotoJP", size) > max_w:
        while text and pdfmetrics.stringWidth(text + "…", "NotoJP", size) > max_w:
            text = text[:-1]
        text += "…"
    c.setFont("NotoJP", size)
    c.setFillColor(DARK)
    c.drawString(x, y_base, text)


def chart_pages(c, start_page):
    """Kanji list table, 28 rows per page. Returns next free page number."""
    per = 28
    page = start_page
    for chunk_i in range(0, len(KANJI), per):
        chunk = KANJI[chunk_i:chunk_i + per]
        centered(c, "The 181 Kanji - Full List", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
        centered(c, "ON readings in katakana, KUN readings in hiragana",
                 W / 2, H - 1.22 * inch, "NotoJP", 10.5, MUTED)
        left = 0.55 * inch
        table_w = W - 1.1 * inch
        # inch offsets: No, Kanji, ON, KUN, Meaning, Strokes
        cols = [0.0, 0.40, 0.95, 2.50, 4.35, 6.90]
        # usable text width per text column (next column offset minus a pad)
        col_w = {2: (cols[3] - cols[2]) * inch - 6,
                 3: (cols[4] - cols[3]) * inch - 6,
                 4: (cols[5] - cols[4]) * inch - 6}
        top = H - 1.60 * inch
        row_h = 0.245 * inch
        # header
        c.saveState()
        c.setFillColor(TEAL)
        c.roundRect(left, top - row_h, table_w, row_h, 3, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("NotoJPB", 10)
        for x, t in zip(cols, ["No.", "Kanji", "ON", "KUN", "Meaning", "Strokes"]):
            c.drawString(left + x * inch, top - row_h + 6.5, t)
        c.restoreState()
        for r, k in enumerate(chunk):
            y = top - (r + 2) * row_h
            if r % 2 == 0:
                c.saveState()
                c.setFillColor(LIGHT_BG)
                c.rect(left, y, table_w, row_h, stroke=0, fill=1)
                c.restoreState()
            idx = chunk_i + r
            c.setFont("NotoJP", 10)
            c.setFillColor(MUTED)
            c.drawString(left + cols[0] * inch, y + 6.5, str(idx + 1))
            c.setFont("NotoJP", 13)
            c.setFillColor(DARK)
            c.drawString(left + cols[1] * inch, y + 5.0, k["char"])
            draw_cell(c, ", ".join(k["on"]) or "-", left + cols[2] * inch, y + 6.5, col_w[2])
            draw_cell(c, ", ".join(k["kun"]) or "-", left + cols[3] * inch, y + 6.5, col_w[3])
            draw_cell(c, ", ".join(k["meanings"]), left + cols[4] * inch, y + 6.5, col_w[4])
            c.setFont("NotoJP", 10)
            c.setFillColor(DARK)
            c.drawString(left + cols[5] * inch, y + 6.5, str(k["strokes"]))
        footer(c, page)
        c.showPage()
        page += 1
    return page


def practice_page(c, k, idx, page_no):
    ch = k["char"]
    strokes, numbers = KVG[ch]
    n = len(strokes)
    meaning = ", ".join(k["meanings"])
    centered(c, f"{ch}   -   {meaning}", W / 2, H - 0.92 * inch, "NotoJPB", 21, NAVY)
    c.setFont("NotoJP", 9.5)
    c.setFillColor(MUTED)
    c.drawRightString(W - 0.6 * inch, H - 0.62 * inch, f"No. {idx + 1} of {len(KANJI)}")

    # --- model box ---
    box = 1.10 * inch
    bx = LEFT
    by = H - 1.24 * inch - box
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.rect(bx, by, box, box, stroke=0, fill=1)
    c.restoreState()
    draw_box_frame(c, bx, by, box)
    draw_kana_strokes(c, strokes, bx, by, box, color=NAVY)
    scale = box / 109.0
    c.saveState()
    c.setFont("NotoJPB", 8)
    c.setFillColor(NUM_RED)
    for label, nx, ny in numbers:
        c.drawCentredString(bx + nx * scale, by + box - ny * scale - 2.5, label)
    c.restoreState()

    # --- readings panel beside the model ---
    tx = bx + box + 0.30 * inch
    ty = by + box - 0.22 * inch
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(tx, ty, "Readings")
    rows = [
        ("ON", "  ".join(k["on"]) if k["on"] else "-"),
        ("KUN", "  ".join(k["kun"]) if k["kun"] else "-"),
    ]
    ly = ty
    for label, val in rows:
        ly -= 0.27 * inch
        c.setFont("NotoJPB", 11)
        c.setFillColor(TEAL)
        c.drawString(tx, ly, label)
        c.setFont("NotoJP", 12.5)
        c.setFillColor(DARK)
        c.drawString(tx + 0.52 * inch, ly, val)
    ly -= 0.28 * inch
    c.setFont("NotoJP", 10.5)
    c.setFillColor(MUTED)
    c.drawString(tx, ly, f"{n} stroke{'s' if n > 1 else ''} - the red numbers show where each stroke starts.")

    # --- step-by-step diagrams (adaptive: 1 row up to 8 steps, else 2 rows) ---
    per_row = n if n <= 8 else (n + 1) // 2
    gap_step = 0.24 * inch
    s_step = min(0.80 * inch, (CW - (per_row - 1) * gap_step) / per_row)
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(LEFT, by - 0.25 * inch, "Stroke order, step by step")
    c.setFont("NotoJP", 10.5)
    c.setFillColor(NEW_STROKE)
    c.drawString(LEFT + 2.05 * inch, by - 0.25 * inch, "- the newest stroke is orange")
    yb = by - 0.39 * inch - s_step
    for step in range(1, n + 1):
        r, col = divmod(step - 1, per_row)
        x = LEFT + col * (s_step + gap_step)
        yy = yb - r * (s_step + 0.30 * inch)
        draw_box_frame(c, x, yy, s_step)
        draw_kana_strokes(c, strokes, x, yy, s_step, upto=step,
                          color=DARK, new_color=NEW_STROKE)
        centered(c, f"Step {step}", x + s_step / 2, yy - 0.17 * inch, "NotoJP", 9, MUTED)
        if col < per_row - 1 and step < n:
            c.setFont("NotoJP", 12)
            c.setFillColor(MUTED)
            c.drawCentredString(x + s_step + gap_step / 2, yy + s_step / 2 - 4, ">")
    n_rows = (n + per_row - 1) // per_row
    steps_bottom = yb - (n_rows - 1) * (s_step + 0.30 * inch)

    # --- trace row (smaller boxes when the step diagrams needed 2 rows) ---
    # v2: 0.56in (was 0.62in) on two-row pages - with the widened step /
    # trace gap below, this keeps the page bottom clear of the footer.
    s = 0.80 * inch if n_rows == 1 else 0.56 * inch
    gap = (CW - 5 * s) / 4
    # v2: the trace section starts 0.10in lower than in v1, where the
    # last "Step N" label sat 0.6pt above this label (near-touching on
    # every page, worst on the 16+ stroke two-row pages).
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(LEFT, steps_bottom - 0.44 * inch, "1. Trace the kanji")
    y1 = steps_bottom - 0.56 * inch - s
    for i in range(5):
        x = LEFT + i * (s + gap)
        draw_box_frame(c, x, y1, s)
        draw_kana_strokes(c, strokes, x, y1, s, color=TRACE)

    # --- free practice (2 rows of 5) ---
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(LEFT, y1 - 0.22 * inch, "2. Write it yourself")
    y2 = y1 - 0.34 * inch - s
    for row in range(2):
        yy = y2 - row * (s + 0.10 * inch)
        for i in range(5):
            draw_box_frame(c, LEFT + i * (s + gap), yy, s)
    prac_bottom = y2 - (s + 0.10 * inch) - s

    # --- example words panel ---
    panel_h = 1.32 * inch
    wy = prac_bottom - 0.16 * inch - panel_h
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.roundRect(LEFT, wy, CW, panel_h, 8, stroke=0, fill=1)
    c.restoreState()
    c.setFont("NotoJPB", 11)
    c.setFillColor(TEAL)
    c.drawString(0.95 * inch, wy + panel_h - 0.26 * inch, "Example words")
    for j, (word, reading, romaji, eng) in enumerate(k["examples"]):
        ry = wy + panel_h - 0.70 * inch - j * 0.44 * inch
        c.setFont("NotoJP", 9)
        c.setFillColor(MUTED)
        c.drawString(0.95 * inch, ry + 0.235 * inch, reading)
        c.setFont("NotoJP", 19)
        c.setFillColor(DARK)
        c.drawString(0.95 * inch, ry, word)
        wk_w = pdfmetrics.stringWidth(word, "NotoJP", 19)
        c.setFont("NotoJP", 12)
        c.setFillColor(HexColor("#37485C"))
        c.drawString(0.95 * inch + wk_w + 0.22 * inch, ry + 0.03 * inch, f"{romaji}  -  {eng}")

    # --- trace the word (first example) ---
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(LEFT, wy - 0.34 * inch, "3. Trace the word")
    ws = 0.55 * inch
    wy2 = wy - 0.46 * inch - ws
    word = k["examples"][0][0]
    for i, ch2 in enumerate(word):
        draw_box_font(c, LEFT + i * (ws + 0.14 * inch), wy2, ws,
                      kana=ch2, kana_color=TRACE, font_size=30)
    footer(c, page_no)


# v2: quiz contents are FROZEN from v1 (the seed-20261123 selection) so
# the external-review fixes could be applied item by item instead of
# reshuffling all 80 items. Reading items are resolved against the
# current data, so v2 example replacements flow into the quiz.
_BY_CHAR = {k["char"]: k for k in KANJI}


def _example_of(ch, word):
    for ex in _BY_CHAR[ch]["examples"]:
        if ex[0] == word:
            return (ch,) + ex
    raise AssertionError(f"quiz item {word} is no longer an example of {ch}")


_READING_ITEMS = [
    ("暗", "暗記"), ("色", "景色"), ("県", "県"), ("院", "退院"), ("弱", "弱点"),
    ("体", "体"), ("服", "服"), ("働", "働き"), ("頭", "頭"), ("文", "文化"),
    ("合", "試合"), ("動", "動く"), ("首", "首"), ("音", "音"),
    ("終", "終わる"),  # #15: was 終る in v1 (okurigana fix)
    ("家", "家族"),    # #16: replaces v1's bare 不 (ふ) item (book kanji only)
    ("開", "開く"), ("住", "住む"), ("病", "病気"), ("黒", "黒い"),
    ("究", "研究者"), ("場", "工場"), ("問", "問題"), ("員", "店員"), ("赤", "赤"),
    ("貸", "貸す"), ("引", "引き出し"),
    ("重", "体重"),    # Quiz 2 #8: was 尊重 (contains non-book 尊)
    ("青", "青い"), ("昼", "昼間"),
    ("作", "作文"), ("転", "運転手"),
    ("門", "校門"),    # Quiz 2 #13: was 門戸 (contains non-book 戸)
    ("味", "味方"),    # Quiz 2 #14: was 趣味 (contains non-book 趣)
    ("薬", "薬物"),
    ("映", "映画館"), ("勉", "勉学"), ("答", "答える"), ("低", "最低"), ("場", "場所"),
]
READING_QUIZ = [_example_of(ch, w) for ch, w in _READING_ITEMS]
# Quiz 1 #17: 開く reads both hiraku and aku - the key accepts both.
_q17 = READING_QUIZ[16]
READING_QUIZ[16] = _q17[:3] + ("hiraku / aku",) + _q17[4:]

_WRITING_CHARS = list("森風暗紙死有広度開急族悪海特民好答堂室屋"
                      "犬界産夜去林進映市兄計用英赤別送区台所妹")
WRITING_QUIZ = [_BY_CHAR[ch] for ch in _WRITING_CHARS]

# Writing-quiz (meaning, reading) pairs default to meanings[0] with the
# first KUN reading. Override where that pairing would be wrong: for 午
# the first meaning "noon" belongs to the ON reading ご, while its KUN
# reading うま goes with "sign of the horse".
QUIZ_PAIR_OVERRIDE = {
    "英": ("English", "エイ"),
    "台": ("a stand", "ダイ"),
    "暗": ("dark", "くらい"),
    # v3 (Quiz 3 #20): v2's ("shop", "オク") still mismatched - shop is
    # the KUN sense (や, as in 本屋); the ON reading オク means roof.
    "屋": ("roof", "オク"),
    # v3 (Quiz 3 #19): v2's "classroom" was wrong - 室 is a room;
    # classroom is 教室. Ask for the ON reading with "room".
    "室": ("room", "シツ"),
    # v3 (Quiz 3 #11): bare "tribe" is too narrow for ゾク - the word
    # learners meet is 家族 (family); prompt with "family group".
    "族": ("family group", "ゾク"),
    # v3 (Quiz 4 #2): 界 alone is not a word for "world" - show the
    # compound it belongs to so the prompt is unambiguous.
    "界": ("world (世界)", "カイ"),
    "計": ("measure", "はかる"),
    "答": ("answer", "こたえ"),
    "有": ("exist", "ある"),
    "度": ("time", "たび"),
    "産": ("give birth", "うむ"),
    "堂": ("hall", "ドウ"),
}


def quiz_pair(k):
    """(meaning, reading) shown for kanji k on the writing quiz pages."""
    if k["char"] in QUIZ_PAIR_OVERRIDE:
        return QUIZ_PAIR_OVERRIDE[k["char"]]
    reading = (k["kun"][0] if k["kun"] else
               (k["on"][0] if k["on"] else "")).replace("(", "").replace(")", "")
    return k["meanings"][0], reading


def reading_quiz_page(c, page_no, quiz_no, items):
    centered(c, f"Quiz {quiz_no} - Word Reading", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    centered(c, "Read each word and write its romaji reading on the line.",
             W / 2, H - 1.24 * inch, "NotoJP", 10.5, MUTED)
    c.setFont("NotoJP", 11)
    c.setFillColor(HexColor("#37485C"))
    c.drawRightString(W - 0.75 * inch, H - 1.52 * inch, "Score: ______ / 20")
    left = LEFT
    top = H - 1.85 * inch
    col_w = CW / 4
    row_h = 1.04 * inch
    for idx, (_ch, word, _reading, _romaji, _eng) in enumerate(items):
        r, col = divmod(idx, 4)
        x = left + col * col_w
        y_top = top - r * row_h
        c.saveState()
        c.setStrokeColor(GUIDE)
        c.setLineWidth(0.6)
        c.rect(x + 4, y_top - row_h + 6, col_w - 8, row_h - 10)
        c.restoreState()
        c.setFont("NotoJP", 9)
        c.setFillColor(MUTED)
        c.drawString(x + 0.12 * inch, y_top - 0.24 * inch, f"{idx + 1}.")
        centered(c, word, x + col_w / 2, y_top - 0.60 * inch, "NotoJP", 21, DARK)
        c.saveState()
        c.setStrokeColor(GRID)
        c.setLineWidth(0.7)
        c.line(x + 0.25 * inch, y_top - 0.86 * inch, x + col_w - 0.25 * inch, y_top - 0.86 * inch)
        c.restoreState()
    footer(c, page_no)


def writing_quiz_page(c, page_no, quiz_no, items):
    centered(c, f"Quiz {quiz_no} - Kanji Writing", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    centered(c, "Write the kanji for each meaning and reading in the box.",
             W / 2, H - 1.24 * inch, "NotoJP", 10.5, MUTED)
    c.setFont("NotoJP", 11)
    c.setFillColor(HexColor("#37485C"))
    c.drawRightString(W - 0.75 * inch, H - 1.52 * inch, "Score: ______ / 20")
    left = LEFT
    top = H - 1.80 * inch
    col_w = CW / 4
    row_h = 1.13 * inch
    for idx, k in enumerate(items):
        r, col = divmod(idx, 4)
        x = left + col * col_w
        y_top = top - r * row_h
        c.setFont("NotoJP", 9)
        c.setFillColor(MUTED)
        c.drawString(x + 0.10 * inch, y_top - 0.20 * inch, f"{idx + 1}.")
        meaning, reading = quiz_pair(k)
        centered(c, meaning, x + col_w / 2, y_top - 0.22 * inch, "NotoJPB", 10.5, DARK)
        centered(c, reading, x + col_w / 2, y_top - 0.40 * inch, "NotoJP", 10.5, MUTED)
        bs = 0.52 * inch
        draw_box_frame(c, x + (col_w - bs) / 2, y_top - 0.42 * inch - bs, bs)
    footer(c, page_no)


def answers_page(c, page_no):
    centered(c, "Answer Key", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    left = LEFT
    half = CW / 2
    # v2: spacing tightened so all four sections plus the closing line
    # fit above the footer (v1 pushed the last section off the page).
    y = H - 1.42 * inch

    def reading_answers(title, items, y):
        c.setFont("NotoJPB", 13)
        c.setFillColor(TEAL)
        c.drawString(left, y, title)
        y -= 0.27 * inch
        for idx, (_ch, word, _reading, romaji, _eng) in enumerate(items):
            r, col = divmod(idx, 2)
            yy = y - r * 0.205 * inch
            c.setFont("NotoJP", 10)
            c.setFillColor(DARK)
            c.drawString(left + col * half, yy, f"{idx + 1}. {word} = {romaji}")
        return y - 10 * 0.205 * inch - 0.24 * inch

    y = reading_answers("Quiz 1 - Word Reading", READING_QUIZ[:20], y)
    y = reading_answers("Quiz 2 - Word Reading", READING_QUIZ[20:], y)
    for qi, items in enumerate((WRITING_QUIZ[:20], WRITING_QUIZ[20:])):
        c.setFont("NotoJPB", 13)
        c.setFillColor(TEAL)
        c.drawString(left, y, f"Quiz {3 + qi} - Kanji Writing")
        y -= 0.28 * inch
        col_w = CW / 5
        for idx, k in enumerate(items):
            r, col = divmod(idx, 5)
            yy = y - r * 0.26 * inch
            c.setFont("NotoJP", 11)
            c.setFillColor(DARK)
            c.drawString(left + col * col_w, yy, f"{idx + 1}. {k['char']}")
        y = y - 4 * 0.26 * inch - 0.24 * inch
    centered(c, "Well done - you can now read and write 181 more kanji!",
             W / 2, y - 0.05 * inch, "NotoJPB", 13, TEAL)
    footer(c, page_no)


def credit_page(c, page_no):
    centered(c, "Credits and Sources", W / 2, H - 1.10 * inch, "NotoJPB", 19, NAVY)
    left = 0.9 * inch
    max_w = W - 1.8 * inch
    lines = [
        ("NotoJPB", 12, DARK, "Stroke order diagrams - KanjiVG (CC BY-SA 3.0)"),
        ("NotoJP", 10.5, MUTED,
         "Stroke order diagrams based on KanjiVG data (https://kanjivg.tagaini.net), "
         "licensed under CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/). "
         "KanjiVG is a vector graphics project by Ulrich Apel and contributors "
         "describing the stroke order and structure of Japanese kanji and kana."),
        ("NotoJPB", 12, DARK, "Kanji list - former JLPT Level 3 set (community list)"),
        ("NotoJP", 10.5, MUTED,
         "The 181 kanji in this book are the classic JLPT N4 set: the kanji of "
         "the former JLPT Level 3, beyond the 103 kanji of N5. The set follows "
         "the old-Level-3 tags of KANJIDIC2 and is identical in set and order "
         "to the published N4 list at nihongokanji.com, which follows the old "
         "JLPT Test Content Specifications - the same tradition as the "
         "community JLPT lists by Jonathan Waller (tanos.co.uk, CC BY). "
         "The JLPT does not publish an official kanji or vocabulary list, so "
         "treat the N4 level as a widely used study guide, not an official syllabus."),
        ("NotoJPB", 12, DARK, "Readings, meanings and examples - KANJIDIC2 / JMdict / OpenJLPT"),
        ("NotoJP", 10.5, MUTED,
         "Readings, meanings and stroke counts come from KANJIDIC2 and JMdict, "
         "dictionary files from the Electronic Dictionary Research and "
         "Development Group (EDRDG, https://www.edrdg.org/), used under the "
         "EDRDG licence (https://www.edrdg.org/edrdg/licence.html; KANJIDIC2: "
         "CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/), with "
         "example vocabulary also drawn from OpenJLPT "
         "(https://github.com/evanclan/OpenJLPT, CC BY-SA 4.0)."),
        ("NotoJP", 10.5, MUTED,
         "Thank you for learning with this workbook - and thank you to the "
         "KanjiVG, OpenJLPT and EDRDG communities for making careful Japanese "
         "language data freely available."),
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
    out = os.path.join(BASE, "japanese-kanji-n4-workbook-v3.pdf")
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Japanese Kanji Workbook - JLPT N4 - 181 Essential Kanji")
    c.setAuthor("JapanAtlas")
    c.setCreator("JapanAtlas")
    page = 1
    cover(c)
    c.showPage()
    page += 1
    howto_page(c, page)
    c.showPage()
    page = chart_pages(c, page + 1)  # chart_pages increments internally
    for i, k in enumerate(KANJI):
        practice_page(c, k, i, page)
        c.showPage()
        page += 1
    reading_quiz_page(c, page, 1, READING_QUIZ[:20]); c.showPage(); page += 1
    reading_quiz_page(c, page, 2, READING_QUIZ[20:]); c.showPage(); page += 1
    writing_quiz_page(c, page, 3, WRITING_QUIZ[:20]); c.showPage(); page += 1
    writing_quiz_page(c, page, 4, WRITING_QUIZ[20:]); c.showPage(); page += 1
    answers_page(c, page); c.showPage(); page += 1
    credit_page(c, page); c.showPage()
    c.save()
    print(f"written: {out}  pages={page}")


if __name__ == "__main__":
    main()

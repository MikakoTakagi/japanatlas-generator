#!/usr/bin/env python3
"""Japanese Hiragana & Katakana Writing Practice Workbook - v1 generator.
US Letter, print-ready layout. Fonts: Noto Sans JP (TTF).
Builds on make_workbook.py (v0): same design language and technique.

v1 changes vs v0:
- Cover retitled for the combined Hiragana & Katakana edition.
- Katakana section added (chart, 46 practice pages, dakuten page).
  Katakana stroke counts cross-checked 2026-11-19 against two independent
  references (namedic.jp kana stroke list; kanji123.org katakana stroke-order
  guide) - both agree with the KanjiVG-style counts used here for all 46.
- Quiz section added (hiragana reading, katakana reading, word reading,
  answer key). Quiz items are sampled with a fixed seed so the answer key
  always matches.
- Fix: chart-page romaji labels now sit inside their cells (v0 placed them
  slightly below the cell border).
- Fix: practice pages use larger boxes, the example-word note now sits inside
  the word panel, and a "Trace the word" row fills the lower half of the page
  (v0 left ~2.4in of blank space there).
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import random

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
ACCENT = HexColor("#E8A13A")
FOOTER_LABEL = "Hiragana & Katakana Workbook v1"

# kana, romaji, strokes, word_kana, word_romaji, word_english, note(or None)
HIRAGANA = [
    ("あ", "a", 3, "あめ", "ame", "rain", None),
    ("い", "i", 2, "いぬ", "inu", "dog", None),
    ("う", "u", 2, "うみ", "umi", "sea", None),
    ("え", "e", 2, "えき", "eki", "station", None),
    ("お", "o", 3, "おかね", "okane", "money", None),
    ("か", "ka", 3, "かぜ", "kaze", "wind", None),
    ("き", "ki", 4, "きのこ", "kinoko", "mushroom", None),
    ("く", "ku", 1, "くも", "kumo", "cloud", None),
    ("け", "ke", 3, "けむり", "kemuri", "smoke", None),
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
    ("ら", "ra", 2, "らくだ", "rakuda", "camel", None),
    ("り", "ri", 2, "りんご", "ringo", "apple", None),
    ("る", "ru", 1, "るす", "rusu", "being away from home", None),
    ("れ", "re", 2, "れいぞうこ", "reizouko", "refrigerator", None),
    ("ろ", "ro", 1, "ろうそく", "rousoku", "candle", None),
    ("わ", "wa", 2, "わに", "wani", "crocodile", None),
    ("を", "wo", 3, "ほんを よむ", "hon wo yomu", "to read a book", "を is a particle that marks the object of a verb. It is written を but pronounced “o”. It does not start words, so here is a phrase that uses it."),
    ("ん", "n", 1, "ほん", "hon", "book", "ん never starts a word. It appears in the middle or at the end of a word, as in this example."),
]

KATAKANA = [
    ("ア", "a", 2, "アイス", "aisu", "ice cream", None),
    ("イ", "i", 2, "インク", "inku", "ink", None),
    ("ウ", "u", 3, "ウール", "uuru", "wool", None),
    ("エ", "e", 3, "エアコン", "eakon", "air conditioner", None),
    ("オ", "o", 3, "オレンジ", "orenji", "orange", None),
    ("カ", "ka", 2, "カメラ", "kamera", "camera", None),
    ("キ", "ki", 3, "キーボード", "kiiboodo", "keyboard", None),
    ("ク", "ku", 2, "クッキー", "kukkii", "cookie", None),
    ("ケ", "ke", 3, "ケーキ", "keeki", "cake", None),
    ("コ", "ko", 2, "コーヒー", "koohii", "coffee", None),
    ("サ", "sa", 3, "サッカー", "sakkaa", "soccer", None),
    ("シ", "shi", 3, "シャツ", "shatsu", "shirt", None),
    ("ス", "su", 2, "スプーン", "supuun", "spoon", None),
    ("セ", "se", 2, "セーター", "seetaa", "sweater", None),
    ("ソ", "so", 2, "ソファ", "sofa", "sofa", None),
    ("タ", "ta", 3, "タクシー", "takushii", "taxi", None),
    ("チ", "chi", 3, "チーズ", "chiizu", "cheese", None),
    ("ツ", "tsu", 3, "ツナ", "tsuna", "tuna", None),
    ("テ", "te", 3, "テレビ", "terebi", "TV", None),
    ("ト", "to", 2, "トマト", "tomato", "tomato", None),
    ("ナ", "na", 2, "ナイフ", "naifu", "knife", None),
    ("ニ", "ni", 2, "ニュース", "nyuusu", "news", None),
    ("ヌ", "nu", 2, "ヌードル", "nuudoru", "noodles", None),
    ("ネ", "ne", 4, "ネクタイ", "nekutai", "necktie", None),
    ("ノ", "no", 1, "ノート", "nooto", "notebook", None),
    ("ハ", "ha", 2, "ハンバーガー", "hanbaagaa", "hamburger", None),
    ("ヒ", "hi", 2, "ヒーター", "hiitaa", "heater", None),
    ("フ", "fu", 1, "フォーク", "fooku", "fork", None),
    ("ヘ", "he", 1, "ヘルメット", "herumetto", "helmet", None),
    ("ホ", "ho", 4, "ホテル", "hoteru", "hotel", None),
    ("マ", "ma", 2, "マスク", "masuku", "mask", None),
    ("ミ", "mi", 3, "ミルク", "miruku", "milk", None),
    ("ム", "mu", 2, "ムービー", "muubii", "movie", None),
    ("メ", "me", 2, "メロン", "meron", "melon", None),
    ("モ", "mo", 3, "モニター", "monitaa", "monitor", None),
    ("ヤ", "ya", 2, "ヤカン", "yakan", "kettle", None),
    ("ユ", "yu", 2, "ユニフォーム", "yunifoomu", "uniform", None),
    ("ヨ", "yo", 3, "ヨーグルト", "yooguruto", "yogurt", None),
    ("ラ", "ra", 2, "ラジオ", "rajio", "radio", None),
    ("リ", "ri", 2, "リモコン", "rimokon", "remote control", None),
    ("ル", "ru", 2, "ルール", "ruuru", "rule", None),
    ("レ", "re", 1, "レモン", "remon", "lemon", None),
    ("ロ", "ro", 3, "ロボット", "robotto", "robot", None),
    ("ワ", "wa", 2, "ワイン", "wain", "wine", None),
    ("ヲ", "wo", 3, "テレビヲ ミル", "terebi wo miru", "to watch TV", "ヲ is the katakana form of the object particle, but it is almost never used in modern Japanese. The example is for explanation only - normally you would write テレビを見る with the hiragana を."),
    ("ン", "n", 2, "パン", "pan", "bread", "ン never starts a word. It appears in the middle or at the end of a word, as in this example."),
]

GRID_ROWS_H = [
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
GRID_ROWS_K = [
    ["ア", "イ", "ウ", "エ", "オ"],
    ["カ", "キ", "ク", "ケ", "コ"],
    ["サ", "シ", "ス", "セ", "ソ"],
    ["タ", "チ", "ツ", "テ", "ト"],
    ["ナ", "ニ", "ヌ", "ネ", "ノ"],
    ["ハ", "ヒ", "フ", "ヘ", "ホ"],
    ["マ", "ミ", "ム", "メ", "モ"],
    ["ヤ", None, "ユ", None, "ヨ"],
    ["ラ", "リ", "ル", "レ", "ロ"],
    ["ワ", None, None, None, "ヲ"],
]

DAKUTEN_H = [
    [("が", "ga"), ("ぎ", "gi"), ("ぐ", "gu"), ("げ", "ge"), ("ご", "go")],
    [("ざ", "za"), ("じ", "ji"), ("ず", "zu"), ("ぜ", "ze"), ("ぞ", "zo")],
    [("だ", "da"), ("ぢ", "ji"), ("づ", "zu"), ("で", "de"), ("ど", "do")],
    [("ば", "ba"), ("び", "bi"), ("ぶ", "bu"), ("べ", "be"), ("ぼ", "bo")],
    [("ぱ", "pa"), ("ぴ", "pi"), ("ぷ", "pu"), ("ぺ", "pe"), ("ぽ", "po")],
]
DAKUTEN_K = [
    [("ガ", "ga"), ("ギ", "gi"), ("グ", "gu"), ("ゲ", "ge"), ("ゴ", "go")],
    [("ザ", "za"), ("ジ", "ji"), ("ズ", "zu"), ("ゼ", "ze"), ("ゾ", "zo")],
    [("ダ", "da"), ("ヂ", "ji"), ("ヅ", "zu"), ("デ", "de"), ("ド", "do")],
    [("バ", "ba"), ("ビ", "bi"), ("ブ", "bu"), ("ベ", "be"), ("ボ", "bo")],
    [("パ", "pa"), ("ピ", "pi"), ("プ", "pu"), ("ペ", "pe"), ("ポ", "po")],
]

# word reading quiz: word, romaji, english
WORD_QUIZ = [
    ("さくら", "sakura", "cherry blossom"),
    ("ねこ", "neko", "cat"),
    ("すいか", "suika", "watermelon"),
    ("とり", "tori", "bird"),
    ("ゆき", "yuki", "snow"),
    ("コーヒー", "koohii", "coffee"),
    ("テレビ", "terebi", "TV"),
    ("カメラ", "kamera", "camera"),
    ("パン", "pan", "bread"),
    ("ホテル", "hoteru", "hotel"),
]

_rng = random.Random(20261119)
QUIZ_H = _rng.sample(HIRAGANA, 20)
QUIZ_K = _rng.sample(KATAKANA, 20)


def centered(c, text, cx, y, font, size, color):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(cx, y, text)


def draw_guides(c, x, y, s):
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
        c.drawCentredString(x + s / 2, y + s / 2 - font_size * 0.36, kana)
    c.restoreState()


def footer(c, page_no):
    c.setFont("NotoJP", 8)
    c.setFillColor(HexColor("#7A8CA3"))
    c.drawString(0.6 * inch, 0.45 * inch, FOOTER_LABEL)
    c.drawRightString(W - 0.6 * inch, 0.45 * inch, str(page_no))


def wrap_text(text, font, size, max_width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if pdfmetrics.stringWidth(trial, font, size) > max_width and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def cover(c):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(TEAL)
    c.rect(0, H - 1.15 * inch, W, 0.10 * inch, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, 1.05 * inch, W, 0.10 * inch, stroke=0, fill=1)
    centered(c, "Japanese Hiragana & Katakana", W / 2, H - 2.35 * inch, "NotoJPB", 29, white)
    centered(c, "Writing Practice Workbook", W / 2, H - 3.05 * inch, "NotoJPB", 33, white)
    centered(c, "ひらがな・カタカナ れんしゅう", W / 2, H - 3.80 * inch, "NotoJP", 20, HexColor("#BCD3EA"))
    centered(c, "あ い う え お か き く け こ", W / 2, H - 4.75 * inch, "NotoJP", 23, white)
    centered(c, "ア イ ウ エ オ カ キ ク ケ コ", W / 2, H - 5.30 * inch, "NotoJP", 23, HexColor("#BCD3EA"))
    centered(c, "Trace, copy, and master all 92 basic kana - 46 hiragana and 46 katakana.", W / 2, H - 6.10 * inch, "NotoJP", 12.5, HexColor("#D7E3F2"))
    centered(c, "Stroke order  -  Tracing guides  -  Example words  -  Reading quizzes", W / 2, H - 6.42 * inch, "NotoJP", 11, HexColor("#9FB8D4"))
    centered(c, "Name: ________________________________", W / 2, 1.55 * inch, "NotoJP", 12, white)


def chart_page(c, page_no, script_name, data, grid_rows, n_kana, n_note):
    by_kana = {d[0]: d for d in data}
    centered(c, f"{script_name} Chart - The 46 Basic Sounds", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    centered(c, "Read each row left to right: a - i - u - e - o", W / 2, H - 1.22 * inch, "NotoJP", 10.5, MUTED)
    left = 0.75 * inch
    top = H - 1.55 * inch
    col_w = (W - 1.5 * inch) / 5
    row_h = 0.62 * inch
    for r, row in enumerate(grid_rows):
        y_top = top - r * row_h
        for col, kana in enumerate(row):
            if kana is None:
                continue
            d = by_kana[kana]
            x = left + col * col_w
            c.saveState()
            c.setStrokeColor(GUIDE)
            c.setLineWidth(0.6)
            c.rect(x + 3, y_top - row_h + 5, col_w - 6, row_h - 9)
            c.restoreState()
            centered(c, kana, x + col_w / 2, y_top - 0.37 * inch, "NotoJP", 21, DARK)
            centered(c, d[1], x + col_w / 2, y_top - 0.515 * inch, "NotoJP", 9, MUTED)
    y_n = top - 10 * row_h - 0.30 * inch
    c.saveState()
    c.setStrokeColor(GUIDE)
    c.setLineWidth(0.6)
    c.rect(left + 3, y_n - 0.42 * inch, col_w - 6, row_h - 9)
    c.restoreState()
    centered(c, n_kana, left + col_w / 2, y_n - 0.155 * inch, "NotoJP", 21, DARK)
    centered(c, "n", left + col_w / 2, y_n - 0.30 * inch, "NotoJP", 9, MUTED)
    c.setFont("NotoJP", 10)
    c.setFillColor(MUTED)
    c.drawString(left + col_w + 0.15 * inch, y_n - 0.24 * inch, n_note)
    footer(c, page_no)


def practice_page(c, d, page_no):
    kana, romaji, strokes, wk, wr, we, note = d
    centered(c, f"{kana}   -   {romaji}", W / 2, H - 0.92 * inch, "NotoJPB", 22, NAVY)

    # --- model box ---
    box = 1.60 * inch
    bx = 0.75 * inch
    by = H - 3.00 * inch
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.rect(bx, by, box, box, stroke=0, fill=1)
    c.restoreState()
    draw_box(c, bx, by, box, kana=kana, kana_color=NAVY, font_size=88)

    # stroke-order badges beside the model
    tx = bx + box + 0.30 * inch
    ty = by + box - 0.28 * inch
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(tx, ty, "Stroke order")
    c.setFont("NotoJP", 10.5)
    c.setFillColor(MUTED)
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
            c.setFillColor(MUTED)
            c.drawCentredString(cx + r + 0.11 * inch, cy - 3.8, ">")
        cx += (2 * r + 0.22 * inch)
    c.setFont("NotoJP", 10.5)
    c.setFillColor(MUTED)
    c.drawString(tx, cy - 0.52 * inch, "Write from top to bottom, left to right.")
    c.drawString(tx, cy - 0.74 * inch, "Say the sound out loud as you write.")

    # --- trace row (5) ---
    s = 1.00 * inch
    gap = (W - 1.5 * inch - 5 * s) / 4
    y1 = by - 0.58 * inch - s
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, y1 + s + 0.16 * inch, "1. Trace the character")
    for i in range(5):
        draw_box(c, 0.75 * inch + i * (s + gap), y1, s, kana=kana, kana_color=TRACE, font_size=54)

    # --- free practice (10 = 2 rows of 5) ---
    y2 = y1 - 0.58 * inch - s
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, y2 + s + 0.16 * inch, "2. Write it yourself")
    for row in range(2):
        yy = y2 - row * (s + 0.18 * inch)
        for i in range(5):
            draw_box(c, 0.75 * inch + i * (s + gap), yy, s)

    # --- word example ---
    word_h = 1.42 * inch if note else 1.05 * inch
    wy = (y2 - (s + 0.18 * inch)) - 0.32 * inch - word_h
    c.saveState()
    c.setFillColor(LIGHT_BG)
    c.roundRect(0.75 * inch, wy, W - 1.5 * inch, word_h, 8, stroke=0, fill=1)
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

    # --- trace the word ---
    c.setFont("NotoJPB", 12)
    c.setFillColor(DARK)
    c.drawString(0.75 * inch, wy - 0.38 * inch, "3. Trace the word")
    ws = 0.58 * inch
    wy2 = wy - 0.52 * inch - ws
    chars = [ch for ch in wk if ch != " "]
    for i, ch in enumerate(chars):
        draw_box(c, 0.75 * inch + i * (ws + 0.14 * inch), wy2, ws, kana=ch, kana_color=TRACE, font_size=30)
    footer(c, page_no)


def dakuten_page(c, page_no, script_name, rows, n_note_char):
    centered(c, "Voiced Sounds - Dakuten and Handakuten", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    lines = [
        "Adding two small strokes (dakuten) to k, s, t and h sounds makes them voiced: g, z, d, b.",
        "Adding a small circle (handakuten) to h sounds makes the p sounds.",
        "Readings only on this page - use the same writing practice as the basic characters.",
    ]
    for i, ln in enumerate(lines):
        centered(c, ln, W / 2, H - 1.30 * inch - i * 0.22 * inch, "NotoJP", 11, HexColor("#37485C"))
    left = 0.75 * inch
    top = H - 2.15 * inch
    col_w = (W - 1.5 * inch) / 5
    row_h = 0.80 * inch
    for r, cells in enumerate(rows):
        y_top = top - r * row_h
        for col, (kana, romaji) in enumerate(cells):
            x = left + col * col_w
            c.saveState()
            c.setStrokeColor(GUIDE)
            c.setLineWidth(0.6)
            c.rect(x + 3, y_top - row_h + 5, col_w - 6, row_h - 9)
            c.restoreState()
            centered(c, kana, x + col_w / 2, y_top - 0.50 * inch, "NotoJP", 24, DARK)
            centered(c, romaji, x + col_w / 2, y_top - 0.665 * inch, "NotoJP", 9.5, MUTED)
    y_end = top - 5 * row_h - 0.35 * inch
    c.setFont("NotoJP", 11)
    c.setFillColor(HexColor("#37485C"))
    c.drawString(left, y_end, "Tip:  ji and zu each have two spellings. The first spelling in each pair above is the common one;")
    c.drawString(left, y_end - 0.22 * inch, "the second appears in a smaller set of words.")
    centered(c, f"Great work - you can now read every basic {script_name.lower()} sound!", W / 2, y_end - 0.75 * inch, "NotoJPB", 13, TEAL)
    footer(c, page_no)


def quiz_kana_page(c, page_no, quiz_no, script_name, items):
    centered(c, f"Quiz {quiz_no} - {script_name} Reading", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    centered(c, "Write the romaji reading under each kana. No peeking at the charts!", W / 2, H - 1.24 * inch, "NotoJP", 10.5, MUTED)
    c.setFont("NotoJP", 11)
    c.setFillColor(HexColor("#37485C"))
    c.drawRightString(W - 0.75 * inch, H - 1.52 * inch, "Score: ______ / 20")
    left = 0.75 * inch
    top = H - 1.85 * inch
    col_w = (W - 1.5 * inch) / 4
    row_h = 1.04 * inch
    for idx, d in enumerate(items):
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
        centered(c, d[0], x + col_w / 2, y_top - 0.62 * inch, "NotoJP", 30, DARK)
        c.saveState()
        c.setStrokeColor(GRID)
        c.setLineWidth(0.7)
        c.line(x + 0.30 * inch, y_top - 0.86 * inch, x + col_w - 0.30 * inch, y_top - 0.86 * inch)
        c.restoreState()
    footer(c, page_no)


def quiz_word_page(c, page_no):
    centered(c, "Quiz 3 - Word Reading", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    centered(c, "Read each word and write its romaji reading on the line.", W / 2, H - 1.24 * inch, "NotoJP", 10.5, MUTED)
    c.setFont("NotoJP", 11)
    c.setFillColor(HexColor("#37485C"))
    c.drawRightString(W - 0.75 * inch, H - 1.52 * inch, "Score: ______ / 10")
    left = 0.75 * inch
    top = H - 1.85 * inch
    col_w = (W - 1.5 * inch) / 2
    row_h = 1.04 * inch
    for idx, (word, _romaji, _eng) in enumerate(WORD_QUIZ):
        r, col = divmod(idx, 2)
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
        c.setFont("NotoJP", 25)
        c.setFillColor(DARK)
        c.drawString(x + 0.42 * inch, y_top - 0.55 * inch, word)
        c.saveState()
        c.setStrokeColor(GRID)
        c.setLineWidth(0.7)
        c.line(x + 0.30 * inch, y_top - 0.86 * inch, x + col_w - 0.30 * inch, y_top - 0.86 * inch)
        c.restoreState()
    footer(c, page_no)


def answers_page(c, page_no):
    centered(c, "Answer Key", W / 2, H - 0.95 * inch, "NotoJPB", 19, NAVY)
    left = 0.75 * inch
    col_w = (W - 1.5 * inch) / 5
    y = H - 1.55 * inch

    def kana_answers(title, items, y):
        c.setFont("NotoJPB", 13)
        c.setFillColor(TEAL)
        c.drawString(left, y, title)
        y -= 0.34 * inch
        for idx, d in enumerate(items):
            r, col = divmod(idx, 5)
            yy = y - r * 0.30 * inch
            c.setFont("NotoJP", 11)
            c.setFillColor(DARK)
            c.drawString(left + col * col_w, yy, f"{idx + 1}. {d[0]} = {d[1]}")
        return y - 4 * 0.30 * inch - 0.35 * inch

    y = kana_answers("Quiz 1 - Hiragana Reading", QUIZ_H, y)
    y = kana_answers("Quiz 2 - Katakana Reading", QUIZ_K, y)
    c.setFont("NotoJPB", 13)
    c.setFillColor(TEAL)
    c.drawString(left, y, "Quiz 3 - Word Reading")
    y -= 0.34 * inch
    half = (W - 1.5 * inch) / 2
    for idx, (word, romaji, eng) in enumerate(WORD_QUIZ):
        r, col = divmod(idx, 2)
        yy = y - r * 0.30 * inch
        c.setFont("NotoJP", 11)
        c.setFillColor(DARK)
        c.drawString(left + col * half, yy, f"{idx + 1}. {word} = {romaji} ({eng})")
    y = y - 5 * 0.30 * inch - 0.30 * inch
    centered(c, "Well done - you can now read all 92 basic kana!", W / 2, y, "NotoJPB", 13, TEAL)
    footer(c, page_no)


def main():
    out = os.path.join(BASE, "japanese-kana-workbook-v1.pdf")
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("Japanese Hiragana & Katakana Writing Practice Workbook")
    c.setAuthor("Kana Workbook v1")
    page = 1
    cover(c)
    c.showPage()

    # --- Part 1: Hiragana (v0 content) ---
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

    # --- Part 2: Katakana ---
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

    # --- Part 3: Quizzes ---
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
    c.save()
    print(f"written: {out}  pages={page}")


if __name__ == "__main__":
    main()

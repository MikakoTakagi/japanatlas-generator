#!/usr/bin/env python3
"""Etsy listing images for the JapanAtlas Anki decks (2700x2025, 4:3).
Same design language as the workbook listing images (navy/teal/orange).
Card mocks are drawn from the real .apkg note data (read from the decks'
verified source tables, identical to the shipped decks)."""
import os
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "/home/hatch/workspace/goals/5-etsy-pdf"
WB = f"{BASE}/workbook"
sys.path.insert(0, WB)
import make_workbook_v1 as kana_data  # noqa: E402
import kanji_data_v3  # noqa: E402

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
CARD_NAVY = (31, 58, 95)      # #1F3A5F - deck card character color
CARD_TEAL = (46, 125, 107)     # #2E7D6B - deck card romaji color
CARD_GRAY = (90, 110, 135)     # #5A6E87 - deck card script label
CARD_FOOT = (157, 178, 200)    # #9DB2C8 - deck card footer


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def shadow(canvas, box, radius=28, alpha=110):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.rounded_rectangle(box, radius=18, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), sh).convert("RGB"), (0, 0))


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


def centered(draw, cx, y, text, fnt, fill):
    bb = draw.textbbox((0, 0), text, font=fnt)
    draw.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), text, font=fnt, fill=fill)
    return bb[3] - bb[1]


def frame():
    canvas = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 26], fill=TEAL)
    d.rectangle([0, H - 26, W, H], fill=ORANGE)
    return canvas


def anki_card(size_w, size_h):
    """Blank white Anki-style card image."""
    card = Image.new("RGB", (size_w, size_h), WHITE)
    return card


# ---------------------------------------------------------------- card mocks
def draw_kana_front(d, box, char, script):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    centered(d, cx, y0 + 130, script.upper(), font(64), CARD_GRAY)
    f = font(560)
    bb = d.textbbox((0, 0), char, font=f)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], (y0 + y1) / 2 - (bb[3] - bb[1]) / 2 - bb[1] + 40),
           char, font=f, fill=CARD_NAVY)


def draw_kana_back(d, box, char, script, romaji, strokes, word, word_romaji, word_en):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    centered(d, cx, y0 + 90, script.upper(), font(56), CARD_GRAY)
    f = font(300)
    bb = d.textbbox((0, 0), char, font=f)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y0 + 190 - bb[1]), char, font=f, fill=CARD_NAVY)
    d.line([x0 + 90, y0 + 620, x1 - 90, y0 + 620], fill=(210, 218, 226), width=4)
    centered(d, cx, y0 + 670, char, font(120), INK)
    centered(d, cx, y0 + 830, romaji, font(96), CARD_TEAL)
    centered(d, cx, y0 + 990, f"Strokes: {strokes}", font(64, bold=False), (68, 68, 68))
    centered(d, cx, y0 + 1100, f"Example: {word} ({word_romaji}) - {word_en}",
             font(68, bold=False), (68, 68, 68))
    centered(d, cx, y1 - 120, "JapanAtlas - Hiragana & Katakana Workbook", font(38, bold=False), CARD_FOOT)


def draw_kanji_front(d, box, char):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    centered(d, cx, y0 + 130, "JLPT N5 KANJI", font(64), CARD_GRAY)
    f = font(560)
    bb = d.textbbox((0, 0), char, font=f)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], (y0 + y1) / 2 - (bb[3] - bb[1]) / 2 - bb[1] + 40),
           char, font=f, fill=CARD_NAVY)


def draw_kanji_back(d, box, char, on, kun, meanings, strokes, ex1, ex2):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    centered(d, cx, y0 + 80, "JLPT N5 KANJI", font(52), CARD_GRAY)
    f = font(260)
    bb = d.textbbox((0, 0), char, font=f)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y0 + 160 - bb[1]), char, font=f, fill=CARD_NAVY)
    d.line([x0 + 90, y0 + 540, x1 - 90, y0 + 540], fill=(210, 218, 226), width=4)
    centered(d, cx, y0 + 590, f"On: {on}", font(66, bold=False), (68, 68, 68))
    centered(d, cx, y0 + 700, f"Kun: {kun}", font(66, bold=False), (68, 68, 68))
    centered(d, cx, y0 + 830, meanings, font(84), INK)
    centered(d, cx, y0 + 970, f"Strokes: {strokes}", font(60, bold=False), (68, 68, 68))
    centered(d, cx, y0 + 1080, ex1, font(60, bold=False), (68, 68, 68))
    centered(d, cx, y0 + 1180, ex2, font(60, bold=False), (68, 68, 68))
    centered(d, cx, y1 - 110, "JapanAtlas - JLPT N5 Kanji Workbook (103)", font(36, bold=False), CARD_FOOT)


# ---------------------------------------------------------------- main image
def main_img(out, char, script_label, badge_num, badge_word, pill1, pill2):
    canvas = frame()
    # left: big Anki card
    cw, ch = 1180, 1560
    cx, cy = 110, (H - ch) // 2
    shadow(canvas, [cx + 14, cy + 18, cx + cw + 14, cy + ch + 18])
    canvas.paste(anki_card(cw, ch), (cx, cy))
    d = ImageDraw.Draw(canvas)
    if script_label == "KANJI":
        draw_kanji_front(d, [cx, cy, cx + cw, cy + ch], char)
    else:
        draw_kana_front(d, [cx, cy, cx + cw, cy + ch], char, script_label)
    # right: badge + pills
    rx = cx + cw + 105
    r = 205
    bcx, bcy = rx + r + 10, 300
    d.ellipse([bcx - r, bcy - r, bcx + r, bcy + r], fill=ORANGE)
    f1 = font(118)
    bb = d.textbbox((0, 0), badge_num, font=f1)
    d.text((bcx - (bb[2] - bb[0]) / 2 - bb[0], bcy - 118 - bb[1]), badge_num, font=f1, fill=NAVY_D)
    f2 = font(84)
    bb = d.textbbox((0, 0), badge_word, font=f2)
    d.text((bcx - (bb[2] - bb[0]) / 2 - bb[0], bcy + 12 - bb[1]), badge_word, font=f2, fill=NAVY_D)
    max_w = W - rx - 70
    y = 640
    _, h1 = pill(d, (rx, y), pill1, TEAL, WHITE, fit_font(d, pill1, max_w))
    y += h1 + 70
    pill(d, (rx, y), pill2, WHITE, NAVY, fit_font(d, pill2, max_w))
    d.text((rx + 6, H - 235), "Anki Deck - Instant Download", font=font(62), fill=(178, 198, 216))
    canvas.save(f"{out}/main.png")


# ---------------------------------------------------------------- front/back
def cards_img(out, kind):
    canvas = frame()
    d = ImageDraw.Draw(canvas)
    centered(d, W // 2, 90, "Front -> Back", font(120), WHITE)
    cw, ch = 1120, 1420
    cy = 330
    x_front, x_back = 130, W - 130 - cw
    for x in (x_front, x_back):
        shadow(canvas, [x + 12, cy + 16, x + cw + 12, cy + ch + 16])
        canvas.paste(anki_card(cw, ch), (x, cy))
    d = ImageDraw.Draw(canvas)
    pill(d, (x_front + 40, cy + 36), "FRONT", TEAL, WHITE, font(52), pad_x=36, pad_y=16)
    pill(d, (x_back + 40, cy + 36), "BACK", ORANGE, NAVY_D, font(52), pad_x=36, pad_y=16)
    # arrow between cards
    ax0, ax1 = x_front + cw + 30, x_back - 30
    ay = cy + ch // 2
    d.line([ax0, ay, ax1 - 40, ay], fill=ORANGE, width=22)
    d.polygon([(ax1, ay), (ax1 - 70, ay - 42), (ax1 - 70, ay + 42)], fill=ORANGE)
    fb = [x_front, cy, x_front + cw, cy + ch]
    bb_ = [x_back, cy, x_back + cw, cy + ch]
    if kind == "kana":
        row = kana_data.HIRAGANA[0]  # あ
        kana, romaji, strokes, word, word_romaji, word_en, _ = row
        draw_kana_front(d, fb, kana, "Hiragana")
        draw_kana_back(d, bb_, kana, "Hiragana", romaji, strokes, word, word_romaji, word_en)
    else:
        e = kanji_data_v3.KANJI[0]  # 日
        ex = e["examples"]
        ex1 = f"{ex[0][0]} ({ex[0][1]} / {ex[0][2]}) - {ex[0][3]}"
        ex2 = f"{ex[1][0]} ({ex[1][1]} / {ex[1][2]}) - {ex[1][3]}"
        draw_kanji_front(d, fb, e["char"])
        draw_kanji_back(d, bb_, e["char"], "、".join(e["on"]), "、".join(e["kun"]),
                        ", ".join(e["meanings"]), e["strokes"], ex1, ex2)
    canvas.save(f"{out}/cards.png")


# ---------------------------------------------------------------- inside grid
def inside_img(out, kind):
    canvas = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 26], fill=TEAL)
    d.rectangle([0, H - 26, W, H], fill=ORANGE)
    if kind == "kana":
        centered(d, W // 2, 80, "All 92 Kana Inside", font(118), NAVY)
        centered(d, W // 2, 250, "46 Hiragana + 46 Katakana - every basic character", font(58, bold=False), INK)
        grids = [("HIRAGANA", [r[0] for r in kana_data.HIRAGANA]),
                 ("KATAKANA", [r[0] for r in kana_data.KATAKANA])]
        gw = 1150
        for gi, (label, chars) in enumerate(grids):
            gx = 130 + gi * (gw + 140)
            gy = 420
            centered(d, gx + gw // 2, gy, label, font(64), TEAL)
            cell = gw // 5
            f = font(120)
            for i, c in enumerate(chars):
                r_, c_ = divmod(i, 5)
                x = gx + c_ * cell + cell // 2
                y = gy + 130 + r_ * 138
                bb = d.textbbox((0, 0), c, font=f)
                d.text((x - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), c, font=f, fill=NAVY)
    else:
        chars = [e["char"] for e in kanji_data_v3.KANJI]
        centered(d, W // 2, 80, "All 103 Kanji Inside", font(118), NAVY)
        centered(d, W // 2, 250, "The classic JLPT N5 set - the former JLPT Level 4 kanji", font(58, bold=False), INK)
        cols = 12
        cell = (W - 260) // cols
        f = font(118)
        for i, c in enumerate(chars):
            r_, c_ = divmod(i, cols)
            x = 130 + c_ * cell + cell // 2
            y = 430 + r_ * 168
            bb = d.textbbox((0, 0), c, font=f)
            d.text((x - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), c, font=f, fill=NAVY)
    canvas.save(f"{out}/inside.png")


# ---------------------------------------------------------------- steps
def steps_img(out):
    canvas = frame()
    d = ImageDraw.Draw(canvas)
    card = [130, 130, W - 130, H - 130]
    d.rounded_rectangle(card, radius=42, fill=WHITE)
    t = "How It Works"
    f_title = font(150)
    bb = d.textbbox((0, 0), t, font=f_title)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 218 - bb[1]), t, font=f_title, fill=NAVY)
    d.rectangle([W // 2 - 210, 445, W // 2 + 210, 461], fill=ORANGE)
    steps = [
        ("1", "Download", "Your .apkg deck file arrives instantly after checkout."),
        ("2", "Import", "Open it in Anki - free on PC and Android. A step-by-step PDF guide is included."),
        ("3", "Review Daily", "Anki's spaced repetition shows each card just before you forget it."),
    ]
    y = 580
    for num, head, body in steps:
        d.ellipse([300, y, 440, y + 140], fill=TEAL)
        centered(d, 370, y + 18, num, font(96), WHITE)
        d.text((520, y - 4), head, font=font(92), fill=NAVY)
        # wrap body to two lines max
        words, lines, cur = body.split(), [], ""
        f_body = font(58, bold=False)
        for wd in words:
            trial = (cur + " " + wd).strip()
            if d.textbbox((0, 0), trial, font=f_body)[2] > W - 560 - 260:
                lines.append(cur); cur = wd
            else:
                cur = trial
        if cur:
            lines.append(cur)
        ly = y + 118
        for ln in lines:
            d.text((520, ly), ln, font=f_body, fill=INK)
            ly += 78
        y += 400
    canvas.save(f"{out}/steps.png")


# ---------------------------------------------------------------- pair
def pair_img(out, wb_name, deck_name):
    canvas = frame()
    d = ImageDraw.Draw(canvas)
    centered(d, W // 2, 110, "Write It. Then Remember It.", font(122), WHITE)
    centered(d, W // 2, 300, "The workbook and the Anki deck are made to work together", font(60, bold=False), (178, 198, 216))
    # two mini cards
    cw, ch = 1120, 1050
    cy = 560
    for i, (head, lines) in enumerate([
        ("WORKBOOK", ["Write each character", "with stroke-order", "diagrams & tracing"]),
        ("ANKI DECK", ["Review on your phone", "with spaced repetition", "- a few minutes a day"]),
    ]):
        x = 130 + i * (cw + 320)
        shadow(canvas, [x + 12, cy + 16, x + cw + 12, cy + ch + 16])
        canvas.paste(anki_card(cw, ch), (x, cy))
    d = ImageDraw.Draw(canvas)
    for i, (head, lines) in enumerate([
        ("WORKBOOK", ["Write each character", "with stroke-order", "diagrams & tracing"]),
        ("ANKI DECK", ["Review on your phone", "with spaced repetition", "- a few minutes a day"]),
    ]):
        x = 130 + i * (cw + 320)
        cx = x + cw // 2
        pill(d, (x + 40, cy + 36), head, TEAL if i == 0 else ORANGE, WHITE if i == 0 else NAVY_D,
             font(52), pad_x=36, pad_y=16)
        ly = cy + 300
        for ln in lines:
            centered(d, cx, ly, ln, font(72, bold=False), INK)
            ly += 105
    centered(d, W // 2, H - 300, "Find both in our shop: JapanAtlas on Etsy", font(64), (178, 198, 216))
    canvas.save(f"{out}/pair.png")


# ---------------------------------------------------------------- features
def features_img(out, title, items):
    canvas = frame()
    d = ImageDraw.Draw(canvas)
    card = [130, 130, W - 130, H - 130]
    d.rounded_rectangle(card, radius=42, fill=WHITE)
    f_title = font(150)
    bb = d.textbbox((0, 0), title, font=f_title)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 218 - bb[1]), title, font=f_title, fill=NAVY)
    d.rectangle([W // 2 - 210, 445, W // 2 + 210, 461], fill=ORANGE)
    f_item = font(88)
    y = 560
    for it in items:
        f_use = fit_font(d, it, W - 260 - 450 + 104, start=88) if d.textbbox((0, 0), it, font=f_item)[2] > W - 260 - 450 else f_item
        d.ellipse([300, y + 8, 392, y + 100], fill=TEAL)
        d.line([322, y + 54, 340, y + 74], fill=WHITE, width=11)
        d.line([340, y + 74, 372, y + 30], fill=WHITE, width=11)
        d.text((450, y - 6), it, font=f_use, fill=INK)
        y += 218
    canvas.save(f"{out}/features.png")


if __name__ == "__main__":
    kana_out = f"{BASE}/listing-images-kana-deck"
    kanji_out = f"{BASE}/listing-images-kanji-deck"
    os.makedirs(kana_out, exist_ok=True)
    os.makedirs(kanji_out, exist_ok=True)

    main_img(kana_out, "あ", "Hiragana", "92", "CARDS", "Hiragana & Katakana", "Anki Flashcards")
    print("kana main")
    cards_img(kana_out, "kana"); print("kana cards")
    inside_img(kana_out, "kana"); print("kana inside")
    steps_img(kana_out); print("kana steps")
    pair_img(kana_out, "Hiragana & Katakana Workbook", "Kana Anki Deck"); print("kana pair")
    features_img(kana_out, "What's Inside", [
        "92 Cards - All Hiragana & Katakana",
        "Reading & Romaji on Every Card",
        "Example Word for Every Kana",
        "Stroke Count Included",
        "Anki App - Free on PC & Android",
        "Spaced Repetition Built In",
    ]); print("kana features")

    main_img(kanji_out, "日", "KANJI", "103", "CARDS", "JLPT N5 Kanji", "Anki Flashcards")
    print("kanji main")
    cards_img(kanji_out, "kanji"); print("kanji cards")
    inside_img(kanji_out, "kanji"); print("kanji inside")
    steps_img(kanji_out); print("kanji steps")
    pair_img(kanji_out, "JLPT N5 Kanji Workbook", "Kanji Anki Deck"); print("kanji pair")
    features_img(kanji_out, "What's Inside", [
        "103 Cards - The Full N5 Kanji Set",
        "ON & KUN Readings + Meanings",
        "Two Example Words per Kanji",
        "Stroke Count on Every Card",
        "Anki App - Free on PC & Android",
        "Spaced Repetition Built In",
    ]); print("kanji features")

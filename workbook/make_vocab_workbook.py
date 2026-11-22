#!/usr/bin/env python3
"""JLPT N5 Vocabulary Workbook - generator (US Letter, print-ready).

674 words from the OpenJLPT community N5 list (CC BY-SA 4.0) — the JLPT
publishes no official vocabulary list; this is stated on the cover, in
the how-to pages and on the credits page. Glosses cross-checked against
JMdict (EDRDG). Examples: screened OpenJLPT/Tatoeba sentences (CC BY
2.0 FR) plus hand-written pattern sentences for this book; readings
generated with SudachiPy and hand-corrected where needed.
Data: vocab_data.json (build_vocab_final.py). Emits quiz_data.json so
verify_vocab.py can check quiz/answer-key consistency independently.
"""
import json
import os
import random

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from make_workbook_v1 import wrap_text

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
FOOTER_LABEL = "JLPT N5 Vocabulary Workbook"
LEFT = 0.75 * inch
CW = W - 1.5 * inch
TOP = H - 0.7 * inch

DATA = json.load(open(os.path.join(BASE, "vocab_data.json"), encoding="utf-8"))
WORDS = DATA["words"]
UNITS = DATA["units"]
TOTAL = DATA["total"]
by_unit = {}
for w in WORDS:
    by_unit.setdefault(w["unit"], []).append(w)

QUIZ = []  # filled during generation; dumped for the verifier


# ---------------------------------------------------------------- helpers
def is_kana(ch):
    return ("ぁ" <= ch <= "ん") or ("ァ" <= ch <= "ン") or ch in "ー・"


def align_ruby(word, reading):
    """Split word into (surface, ruby) segments. Kana in the word anchor
    the reading; kanji runs take the reading up to the next anchor."""
    if word == reading or all(is_kana(c) for c in word):
        return [(word, None)]
    segs, i, j = [], 0, 0
    while i < len(word):
        if is_kana(word[i]):
            # kana run in the word must match the reading at j
            k = i
            while k < len(word) and is_kana(word[k]):
                k += 1
            run = word[i:k]
            if reading[j:j + len(run)] != run:
                return [(word, reading)]  # fallback: whole-word ruby
            segs.append((run, None))
            j += len(run)
            i = k
        else:
            k = i
            while k < len(word) and not is_kana(word[k]):
                k += 1
            run = word[i:k]
            # reading for this kanji run: up to the next kana anchor
            if k < len(word):
                anchor = word[k]
                nxt = reading.find(anchor, j)
                if nxt < 0:
                    return [(word, reading)]
                segs.append((run, reading[j:nxt]))
                j = nxt
            else:
                segs.append((run, reading[j:]))
                j = len(reading)
            i = k
    if j != len(reading):
        return [(word, reading)]
    return segs


def draw_ruby_word(c, word, reading, x, y, size=15):
    """Draw headword at baseline y with furigana above kanji segments.
    Returns the total width drawn."""
    segs = align_ruby(word, reading)
    cx = x
    for surf, ruby in segs:
        c.setFont("NotoJPB", size)
        wdt = pdfmetrics.stringWidth(surf, "NotoJPB", size)
        if ruby:
            c.setFont("NotoJP", size * 0.48)
            rw = pdfmetrics.stringWidth(ruby, "NotoJP", size * 0.48)
            c.setFillColor(MUTED)
            c.drawString(cx + max(0, (wdt - rw) / 2), y + size * 1.02, ruby)
        c.setFillColor(DARK)
        c.setFont("NotoJPB", size)
        c.drawString(cx, y, surf)
        cx += wdt
    return cx - x


def footer(c, page_no):
    c.setFont("NotoJP", 8)
    c.setFillColor(HexColor("#7A8CA3"))
    c.drawString(0.6 * inch, 0.45 * inch, FOOTER_LABEL)
    c.drawRightString(W - 0.6 * inch, 0.45 * inch, str(page_no))


def band(c, y, text, sub=None):
    c.setFillColor(NAVY)
    c.rect(LEFT, y - 0.52 * inch, CW, 0.52 * inch, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("NotoJPB", 14)
    c.drawString(LEFT + 0.15 * inch, y - 0.36 * inch, text)
    if sub:
        c.setFont("NotoJP", 9.5)
        c.drawRightString(LEFT + CW - 0.15 * inch, y - 0.36 * inch, sub)


def para(c, text, x, y, size=10.5, leading=15, font="NotoJP", color=DARK, width=CW):
    c.setFont(font, size)
    c.setFillColor(color)
    for line in wrap_text(text, font, size, width):
        c.drawString(x, y, line)
        y -= leading / 72 * inch
    return y


# ------------------------------------------------------------------- pages
def cover(c):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, H - 1.5 * inch, W, 0.12 * inch, stroke=0, fill=1)
    c.rect(0, 1.35 * inch, W, 0.12 * inch, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("NotoJPB", 15)
    c.drawCentredString(W / 2, H - 2.2 * inch, "JAPANESE LANGUAGE STUDY SERIES")
    c.setFont("NotoJPB", 40)
    c.drawCentredString(W / 2, H - 3.3 * inch, "JLPT N5")
    c.setFont("NotoJPB", 34)
    c.drawCentredString(W / 2, H - 4.15 * inch, "Vocabulary Workbook")
    c.setFont("NotoJP", 14)
    c.drawCentredString(W / 2, H - 4.85 * inch, "単語 ワークブック")
    c.setFillColor(ACCENT)
    c.setFont("NotoJPB", 20)
    c.drawCentredString(W / 2, H - 5.9 * inch, f"{TOTAL} Essential Words in 20 Themed Units")
    c.setFillColor(white)
    c.setFont("NotoJP", 12)
    lines = [
        "Readings (furigana) · Romaji · Meanings · Example Sentences",
        "Writing Practice · Unit Quizzes · Review Tests · Answer Key",
        "",
        "The JLPT publishes no official vocabulary list. The words in this",
        "book follow the OpenJLPT community N5 list (see Credits, last page).",
    ]
    y = H - 6.7 * inch
    for t in lines:
        c.drawCentredString(W / 2, y, t)
        y -= 0.3 * inch
    c.setFont("NotoJP", 11)
    c.drawCentredString(W / 2, 0.85 * inch, "JapanAtlas  ·  Printable PDF  ·  US Letter")


def howto(c, page):
    band(c, TOP + 0.18 * inch, "How to Use This Book")
    y = TOP - 0.55 * inch
    if page == 1:
        blocks = [
            ("What this book is", "This workbook teaches the core vocabulary you need for the JLPT N5, the beginner level of the Japanese Language Proficiency Test. It contains " + str(TOTAL) + " words, organised into 20 units by theme — greetings, family, time, food, travel, verbs, adjectives and more — so you learn words in groups that belong together."),
            ("A note about the word list", "The JLPT does not publish an official vocabulary list. The words here follow the OpenJLPT community list of N5 vocabulary, and every reading and meaning was cross-checked against JMdict, the standard Japanese–English dictionary database. Treat this book as a solid community-based core list, not an official one."),
            ("What is in each unit", "1) Word list — each word comes with furigana (the small kana reading above the kanji), romaji, a part-of-speech label, one or two beginner-friendly English meanings, and one short example sentence with its reading and translation.  2) Writing practice — trace each word once, then write it twice from memory in the empty boxes.  3) A 10-question quiz at the end of the unit."),
            ("Review tests", "After every five units there is a 20-question review test that mixes the words from those units. Answers for every quiz and test are in the Answer Key near the back."),
        ]
    else:
        blocks = [
            ("A simple study routine", "Work through one unit at a time. Day 1: read the word list out loud, cover the meanings and test yourself. Day 2: do the writing practice and the unit quiz. Day 3: re-do only the words you missed. When you finish five units, take the review test before moving on."),
            ("How to use the examples", "Read each example sentence three ways: first the Japanese, then the kana reading underneath, then check the English. Try changing one word in the sentence — a different day, a different food, a different place — to make your own sentences."),
            ("About romaji", "Romaji in this book follows the kana spelling in a Hepburn style (shi, chi, tsu; long vowels written as in kana — ou, ei and so on, as in arigatou). Use romaji as a support at the start; lean on the kana readings as soon as you can."),
            ("The index", "At the back you will find a full index of all " + str(TOTAL) + " words in kana (gojūon) order, with the unit number for each word, so you can look any word up again quickly."),
        ]
    for title, body in blocks:
        c.setFont("NotoJPB", 12.5)
        c.setFillColor(TEAL)
        c.drawString(LEFT, y, title)
        y -= 0.28 * inch
        y = para(c, body, LEFT, y, size=10.5, leading=15.5)
        y -= 0.22 * inch
    return y


def contents(c):
    band(c, TOP + 0.18 * inch, "Contents")
    y = TOP - 0.6 * inch
    c.setFont("NotoJP", 11)
    for u in UNITS:
        c.setFillColor(DARK)
        c.drawString(LEFT + 0.1 * inch, y, f"Unit {u['no']}")
        c.drawString(LEFT + 1.05 * inch, y, u["title"])
        c.setFillColor(MUTED)
        c.drawRightString(LEFT + CW - 0.1 * inch, y, f"{u['count']} words")
        y -= 0.27 * inch
    y -= 0.15 * inch
    for t in ["Review Tests (after Units 5, 10, 15 and 20)", "Answer Key", "Index (kana order)", "Credits & Sources"]:
        c.setFillColor(DARK)
        c.drawString(LEFT + 0.1 * inch, y, t)
        y -= 0.27 * inch


ENTRY_H = 1.47 * inch


def draw_entry(c, w, x, y_top):
    """One word entry; y_top is the top of its block. Returns new y."""
    y = y_top - 0.30 * inch
    # headword with furigana
    wd = draw_ruby_word(c, w["word"], w["reading"], x, y, size=15)
    hx = x + wd + 0.18 * inch
    c.setFont("NotoJP", 10.5)
    c.setFillColor(MUTED)
    c.drawString(hx, y, w["romaji"])
    rw = pdfmetrics.stringWidth(w["romaji"], "NotoJP", 10.5)
    c.setFont("NotoJP", 9)
    c.setFillColor(TEAL)
    c.drawString(hx + rw + 0.15 * inch, y, w["pos"])
    # meaning
    y -= 0.22 * inch
    c.setFont("NotoJP", 10.5)
    c.setFillColor(DARK)
    c.drawString(x + 0.05 * inch, y, "; ".join(w["meanings"]))
    # example
    y -= 0.21 * inch
    c.setFont("NotoJP", 11)
    c.drawString(x + 0.05 * inch, y, w["example_ja"])
    y -= 0.165 * inch
    c.setFont("NotoJP", 8.5)
    c.setFillColor(MUTED)
    c.drawString(x + 0.05 * inch, y, w["example_reading"])
    y -= 0.18 * inch
    c.setFont("NotoJP", 9.5)
    ex_lines = wrap_text(w["example_en"], "NotoJP", 9.5, CW - 0.1 * inch)
    c.drawString(x + 0.05 * inch, y, ex_lines[0] if ex_lines else "")
    # writing boxes
    y -= 0.28 * inch
    c.setFont("NotoJP", 8)
    c.setFillColor(MUTED)
    c.drawString(x + 0.05 * inch, y + 0.07 * inch, "Write:")
    n = len(w["word"])
    bs = 0.26 * inch if n <= 7 else 0.235 * inch
    bx = x + 0.55 * inch
    c.setStrokeColor(GRID)
    for rep in range(3):
        for i, ch in enumerate(w["word"]):
            c.setStrokeColor(GRID)
            c.rect(bx + i * bs, y - 0.03 * inch, bs, bs, stroke=1, fill=0)
            if rep == 0:
                c.setFont("NotoJP", 12)
                c.setFillColor(TRACE)
                c.drawCentredString(bx + i * bs + bs / 2, y + 0.015 * inch, ch)
        bx += n * bs + 0.18 * inch
    # divider
    c.setStrokeColor(GUIDE)
    c.line(x, y_top - ENTRY_H + 0.045 * inch, x + CW, y_top - ENTRY_H + 0.045 * inch)
    return y_top - ENTRY_H


def unit_pages(c, unit, page_no):
    words = by_unit[unit["no"]]
    chunks = [words[i:i + 6] for i in range(0, len(words), 6)]
    for ci, chunk in enumerate(chunks):
        sub = f"{unit['count']} words" if ci == 0 else None
        band(c, TOP + 0.18 * inch, f"Unit {unit['no']} — {unit['title']}", sub)
        y = TOP - 0.45 * inch
        for w in chunk:
            y = draw_entry(c, w, LEFT, y)
        page_no += 1
        footer(c, page_no)
        c.showPage()
    return page_no


def make_questions(words_pool, targets, seed, kind):
    """Build multiple-choice questions. Returns list of dicts and records
    them into QUIZ for the verifier."""
    rng = random.Random(seed)
    qs = []
    for i, w in enumerate(targets):
        mode = i % 4 if kind == "unit" else i % 3
        others = [o for o in words_pool if o["word"] != w["word"]]
        if mode in (1, 3):
            # never offer a word with the same meaning as the target as a
            # distractor — the question would have two correct answers
            diff = [o for o in others if "; ".join(o["meanings"]) != "; ".join(w["meanings"])]
            if len(diff) >= 3:
                others = diff
        if mode == 0:
            prompt = f"What does 「{w['word']}」 mean?"
            correct = "; ".join(w["meanings"])
            pool = ["; ".join(o["meanings"]) for o in others]
        elif mode == 1:
            prompt = f"Which word means “{'; '.join(w['meanings'])}”?"
            correct = w["word"]
            pool = [o["word"] for o in others]
        elif mode == 2 and kind == "unit":
            prompt = f"How do you read 「{w['word']}」?"
            correct = w["reading"]
            pool = [o["reading"] for o in others if o["reading"] != w["reading"]]
        else:
            # cloze: blank out the word in its example if it appears verbatim
            if w["word"] in w["example_ja"]:
                sent = w["example_ja"].replace(w["word"], "＿＿", 1)
                prompt = f"Fill in the blank: {sent}"
                correct = w["word"]
                pool = [o["word"] for o in others]
            else:
                prompt = f"What does 「{w['word']}」 mean?"
                correct = "; ".join(w["meanings"])
                pool = ["; ".join(o["meanings"]) for o in others]
        distract = []
        rng.shuffle(pool)
        for p in pool:
            if p != correct and p not in distract:
                distract.append(p)
            if len(distract) == 3:
                break
        choices = distract + [correct]
        rng.shuffle(choices)
        ans = choices.index(correct)
        qs.append({"prompt": prompt, "choices": choices, "answer": ans, "word": w["word"]})
    QUIZ.append({"kind": kind, "seed": seed, "questions": qs})
    return qs


def quiz_pages(c, unit, page_no):
    words = by_unit[unit["no"]]
    rng = random.Random(1000 + unit["no"])
    targets = rng.sample(words, min(10, len(words)))
    qs = make_questions(words, targets, 2000 + unit["no"], f"unit{unit['no']}")
    band(c, TOP + 0.18 * inch, f"Unit {unit['no']} Quiz", "Choose the best answer")
    y = TOP - 0.62 * inch
    col_x = [LEFT, LEFT + CW / 2 + 0.1 * inch]
    col_y = [y, y]
    for i, q in enumerate(qs, 1):
        col = 0 if i <= 5 else 1
        x = col_x[col]
        yy = col_y[col]
        c.setFont("NotoJPB", 9.5)
        c.setFillColor(DARK)
        for ln in wrap_text(f"{i}. {q['prompt']}", "NotoJPB", 9.5, CW / 2 - 0.25 * inch):
            c.drawString(x, yy, ln)
            yy -= 0.165 * inch
        c.setFont("NotoJP", 9.5)
        for j, ch in enumerate(q["choices"]):
            for ln in wrap_text(f"{'abcd'[j]}) {ch}", "NotoJP", 9.5, CW / 2 - 0.45 * inch):
                c.drawString(x + 0.18 * inch, yy, ln)
                yy -= 0.165 * inch
        col_y[col] = yy - 0.07 * inch
    page_no += 1
    footer(c, page_no)
    c.showPage()
    return page_no


def review_pages(c, upto, page_no):
    pool = [w for u in range(upto - 4, upto + 1) for w in by_unit[u]]
    rng = random.Random(3000 + upto)
    targets = rng.sample(pool, 20)
    qs = make_questions(pool, targets, 4000 + upto, f"review{upto}")
    band(c, TOP + 0.18 * inch, f"Review Test — Units {upto - 4}–{upto}", "20 questions")
    y = TOP - 0.62 * inch
    col_x = [LEFT, LEFT + CW / 2 + 0.1 * inch]
    col_y = [y, y]
    for i, q in enumerate(qs, 1):
        col = 0 if i <= 10 else 1
        x = col_x[col]
        yy = col_y[col]
        c.setFont("NotoJPB", 9.5)
        c.setFillColor(DARK)
        for ln in wrap_text(f"{i}. {q['prompt']}", "NotoJPB", 9.5, CW / 2 - 0.25 * inch):
            c.drawString(x, yy, ln)
            yy -= 0.165 * inch
        c.setFont("NotoJP", 9.5)
        for j, ch in enumerate(q["choices"]):
            for ln in wrap_text(f"{'abcd'[j]}) {ch}", "NotoJP", 9.5, CW / 2 - 0.45 * inch):
                c.drawString(x + 0.18 * inch, yy, ln)
                yy -= 0.165 * inch
        col_y[col] = yy - 0.07 * inch
    page_no += 1
    footer(c, page_no)
    c.showPage()
    return page_no


def answer_key(c, page_no):
    band(c, TOP + 0.18 * inch, "Answer Key")
    y = TOP - 0.6 * inch
    for block in QUIZ:
        title = (f"Unit {block['kind'][4:]} Quiz" if block["kind"].startswith("unit")
                 else f"Review Test (Units {int(block['kind'][6:]) - 4}–{block['kind'][6:]})")
        answers = "   ".join(f"{i + 1}.{'abcd'[q['answer']]}" for i, q in enumerate(block["questions"]))
        c.setFont("NotoJPB", 10.5)
        c.setFillColor(TEAL)
        c.drawString(LEFT, y, title)
        y -= 0.21 * inch
        y = para(c, answers, LEFT + 0.1 * inch, y, size=10, leading=14)
        y -= 0.13 * inch
        if y < 1.0 * inch:
            page_no += 1
            footer(c, page_no)
            c.showPage()
            y = TOP - 0.2 * inch
    page_no += 1
    footer(c, page_no)
    c.showPage()
    return page_no


def to_hira(s):
    return "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in s)


def index_pages(c, page_no):
    band(c, TOP + 0.18 * inch, "Index", "All words in kana order · U = unit")
    entries = sorted(WORDS, key=lambda w: to_hira(w["reading"]))
    per_col = 52
    cols_per_page = 3
    per_page = per_col * cols_per_page
    pages = [entries[i:i + per_page] for i in range(0, len(entries), per_page)]
    for pi, chunk in enumerate(pages):
        if pi > 0:
            band(c, TOP + 0.18 * inch, "Index (continued)")
        y0 = TOP - 0.55 * inch
        for ci in range(cols_per_page):
            col = chunk[ci * per_col:(ci + 1) * per_col]
            x = LEFT + ci * (CW / cols_per_page)
            y = y0
            c.setFont("NotoJP", 8.8)
            for w in col:
                c.setFillColor(DARK)
                c.drawString(x, y, w["word"])
                c.setFillColor(MUTED)
                c.drawString(x + 1.15 * inch, y, w["reading"])
                c.drawRightString(x + CW / cols_per_page - 0.12 * inch, y, f"U{w['unit']}")
                y -= 0.163 * inch
        page_no += 1
        footer(c, page_no)
        c.showPage()
    return page_no


def credits(c, page_no):
    band(c, TOP + 0.18 * inch, "Credits & Sources")
    y = TOP - 0.6 * inch
    blocks = [
        ("Word list", "OpenJLPT — JLPT N5 vocabulary list (community-maintained). Licensed under CC BY-SA 4.0. The JLPT publishes no official vocabulary list; this book is based on that community list."),
        ("Readings & meanings", "JMdict (Japanese Multilingual Dictionary), © The Electronic Dictionary Research and Development Group (EDRDG). Used under the EDRDG licence. Readings and glosses for every word were cross-checked against JMdict during production."),
        ("Example sentences", "Example sentences drawn from the OpenJLPT data set derive from the Tatoeba project (https://tatoeba.org), licensed under CC BY 2.0 FR. Sentences were screened for length, safety and level; unsuitable ones were replaced with original pattern sentences written for this book."),
        ("Sentence readings", "Kana readings for example sentences were generated with SudachiPy / SudachiDict (Apache License 2.0) and corrected by hand where the automatic reading was wrong."),
        ("Fonts", "Noto Sans JP (SIL Open Font License 1.1)."),
        ("About this book", "JLPT N5 Vocabulary Workbook — 674 words in 20 themed units. Published by JapanAtlas as a printable PDF (US Letter). Thank you for studying with us, and good luck with your Japanese!"),
    ]
    for title, body in blocks:
        c.setFont("NotoJPB", 12)
        c.setFillColor(TEAL)
        c.drawString(LEFT, y, title)
        y -= 0.27 * inch
        y = para(c, body, LEFT, y, size=10.5, leading=15.5)
        y -= 0.24 * inch
    page_no += 1
    footer(c, page_no)
    c.showPage()
    return page_no


def main():
    out = os.path.join(BASE, "japanese-vocab-n5-workbook-v1.pdf")
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle("JLPT N5 Vocabulary Workbook — 674 Words in 20 Themed Units")
    c.setAuthor("JapanAtlas")
    page_no = 0
    cover(c)
    c.showPage()
    page_no = 1
    howto(c, 1)
    footer(c, page_no)
    c.showPage()
    page_no += 1
    howto(c, 2)
    footer(c, page_no)
    c.showPage()
    page_no += 1
    contents(c)
    footer(c, page_no)
    c.showPage()
    page_no += 1
    for unit in UNITS:
        page_no = unit_pages(c, unit, page_no)
        page_no = quiz_pages(c, unit, page_no)
        if unit["no"] in (5, 10, 15, 20):
            page_no = review_pages(c, unit["no"], page_no)
    page_no = answer_key(c, page_no)
    page_no = index_pages(c, page_no)
    page_no = credits(c, page_no)
    c.save()
    json.dump(QUIZ, open(os.path.join(BASE, "quiz_data.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("saved", out, "pages:", page_no)


if __name__ == "__main__":
    main()

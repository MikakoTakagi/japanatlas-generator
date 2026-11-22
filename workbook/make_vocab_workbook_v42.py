#!/usr/bin/env python3
"""JLPT N5 Vocabulary Workbook v4.2 - generator (US Letter, print-ready).

v4.2 changes (credit wording + minor unification, from the Claude
final confirmation of v4.1; content otherwise identical to v4.1):
- Credits page: full CC BY-SA 4.0 attribution for the OpenJLPT word
  list (licence URL + explicit adaptation statement) and the EDRDG
  licence URL for JMdict. No licence is claimed for this book itself.
- Spelling unified: "gojuon" -> "gojuuon" in the how-to index note
  (the index head note already used "gojuuon").
- ワイシャツ gloss is "dress shirt" (data: build_vocab_v42.py), so the
  two quiz choices that carried "business shirt" now match the entry.

v4.1 changes (from the Claude final check of v4):
- The index head note now states the full ordering rule (katakana sorted
  as hiragana; dakuten AND handakuten ignored; small kana treated as
  full-size; the long-vowel mark ignored). The order itself is unchanged.
- Quiz correct-answer positions are balanced book-wide: the correct
  choice is placed in a least-used slot (rng tie-break), so each of
  a/b/c/d ends up at ~25% instead of clustering (v4 Unit 14 had 7/10 a).

v2 changes (from the external review of v1):
- All example sentences are original to this book (data: vocab_data_v42.json).
- Quizzes are meaning-based only (JP->EN, EN->JP, reading). No cloze:
  distractors are screened so no second choice can be correct (English
  gloss token-overlap exclusion + synonym-group exclusion + JMdict
  reading-validity exclusion), and no prompt text repeats in the book.
- Furigana segmentation strips prefix/suffix kana (okurigana) so the ruby
  covers kanji only (黄色い -> きいろ over 黄色, 痛い -> いた over 痛).
- Index sort (v4): standard dictionary order — the primary key strips
  dakuten/handakuten, normalises small kana and IGNORES the long-vowel
  mark ー; the original reading breaks ties. The rule is printed at the
  head of the index.
- Quiz distractor sets are unique across the whole book (v4).
- Contents lists printed page numbers (two-pass build); footer numbers
  are continuous from the first how-to page.
Emits quiz_data_v42.json + generation_info_v42.json for verify_vocab_v42.py.
"""
import json
import os
import random
import re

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

DATA = json.load(open(os.path.join(BASE, "vocab_data_v42.json"), encoding="utf-8"))
WORDS = DATA["words"]
UNITS = DATA["units"]
TOTAL = DATA["total"]
by_unit = {}
for w in WORDS:
    by_unit.setdefault(w["unit"], []).append(w)
by_word = {w["word"]: w for w in WORDS}

# JMdict form -> all readings (for the reading-quiz validity exclusion)
_jm = json.load(open(os.path.join(BASE, "sources", "jmdict-eng-3.6.2.json"), encoding="utf-8"))
FORM_READINGS = {}
for _e in _jm["words"]:
    _kanas = [k["text"] for k in _e.get("kana", [])]
    for _f in [k["text"] for k in _e.get("kanji", [])] + _kanas:
        FORM_READINGS.setdefault(_f, set()).update(_kanas)

QUIZ = []  # filled during generation; dumped for the verifier


# ---------------------------------------------------------------- furigana
def is_kana(ch):
    return ("ぁ" <= ch <= "ん") or ("ァ" <= ch <= "ン") or ch in "ー・"


def align_ruby(word, reading):
    """Split word into (surface, ruby) segments; ruby covers KANJI only.

    Prefix/suffix kana of the word that match the reading's ends are
    okurigana/prefix kana and get no ruby. Any kana left in the middle
    (食べ物 etc.) anchors the split of the remaining reading.
    """
    if word == reading or all(is_kana(c) for c in word):
        return [(word, None)]
    w, r = word, reading
    pre = 0
    while pre < len(w) and pre < len(r) and is_kana(w[pre]) and w[pre] == r[pre]:
        pre += 1
    suf = 0
    while (suf < len(w) - pre and suf < len(r) - pre
           and is_kana(w[len(w) - 1 - suf]) and w[len(w) - 1 - suf] == r[len(r) - 1 - suf]):
        suf += 1
    mid_w = w[pre:len(w) - suf] if suf else w[pre:]
    mid_r = r[pre:len(r) - suf] if suf else r[pre:]
    segs = []
    if pre:
        segs.append((w[:pre], None))
    if mid_w:
        if not any(is_kana(c) for c in mid_w):
            segs.append((mid_w, mid_r))
        else:
            segs += _align_middle(mid_w, mid_r)
    if suf:
        segs.append((w[len(w) - suf:], None))
    # safety: segments must rebuild word and reading exactly
    if "".join(s for s, _ in segs) != word:
        return [(word, reading)]
    rebuilt = "".join(rb if rb else s for s, rb in segs)
    if rebuilt != reading:
        return [(word, reading)]
    return segs


def _align_middle(w, r):
    """Word fragment containing both kanji and kana; kana runs anchor."""
    runs = []
    i = 0
    while i < len(w):
        k = i
        kana = is_kana(w[i])
        while k < len(w) and is_kana(w[k]) == kana:
            k += 1
        runs.append((w[i:k], kana))
        i = k
    # kanji runs take the reading span between the surrounding kana anchors
    out = []
    pos = 0
    pending = None
    for run, kana in runs:
        if kana:
            at = r.find(run, pos)
            if pending is not None:
                out.append((pending, r[pos:at]))
                pending = None
            out.append((run, None))
            pos = at + len(run)
        else:
            pending = run
    if pending is not None:
        out.append((pending, r[pos:]))
    return out


def draw_ruby_word(c, word, reading, x, y, size=15):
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


# ------------------------------------------------------------------- pages
STATE = {"phys": 0, "unit_start": {}, "section_start": {}, "review_start": {}}


def footer(c, page_no):
    c.setFont("NotoJP", 8)
    c.setFillColor(HexColor("#7A8CA3"))
    c.drawString(0.6 * inch, 0.45 * inch, FOOTER_LABEL)
    c.drawRightString(W - 0.6 * inch, 0.45 * inch, str(page_no))


def emit(c):
    """Close the current content page: footer number = physical index
    (cover is physical page 0 and carries no number)."""
    footer(c, STATE["phys"])
    c.showPage()
    STATE["phys"] += 1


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
    c.showPage()
    STATE["phys"] = 1


def howto(c, page):
    band(c, TOP + 0.18 * inch, "How to Use This Book")
    y = TOP - 0.55 * inch
    if page == 1:
        blocks = [
            ("What this book is", "This workbook teaches the core vocabulary you need for the JLPT N5, the beginner level of the Japanese Language Proficiency Test. It contains " + str(TOTAL) + " words, organized into 20 units by theme — greetings, family, time, food, travel, verbs, adjectives and more — so you learn words in groups that belong together."),
            ("A note about the word list", "The JLPT does not publish an official vocabulary list. The words here follow the OpenJLPT community list of N5 vocabulary, and every reading and meaning was cross-checked against JMdict, the standard Japanese–English dictionary database. Treat this book as a solid community-based core list, not an official one."),
            ("What is in each unit", "1) Word list — each word comes with furigana (the small kana reading above the kanji), romaji, a part-of-speech label, one or two short, beginner-friendly English meanings, and one short example sentence with its kana reading and translation.  2) Writing practice — trace each word once, then write it twice from memory in the empty boxes.  3) A 10-question quiz at the end of the unit."),
            ("Review tests", "After every five units there is a 20-question review test that mixes the words from those units. Answers for every quiz and test are in the Answer Key near the back."),
        ]
    else:
        blocks = [
            ("A simple study routine", "Work through one unit at a time. Day 1: read the word list out loud, cover the meanings and test yourself. Day 2: do the writing practice and the unit quiz. Day 3: review only the words you missed. When you finish five units, take the review test before moving on."),
            ("How to use the examples", "Read each example sentence three ways: first the Japanese, then the kana reading underneath, then check the English. Every example was written for this book using only simple beginner patterns, so you can safely copy the pattern and swap in other words you know. The kana readings write the particles は, へ and を exactly as they are spelled — は is read \"wa\", へ is read \"e\", and を is read \"o\"."),
            ("About romaji", "Romaji uses a modified Hepburn style based on the kana spelling (shi, chi, tsu; long vowels written as in kana — ou, ei and so on, as in arigatou). Use romaji as a support at the start; lean on the kana readings as soon as you can. In greetings such as こんにちは (konnichiwa) and こんばんは (konbanwa), は is written wa in romaji, just as it is pronounced."),
            ("The index", "At the back you will find a full index of all " + str(TOTAL) + " words in kana (gojuuon) order, with the unit number for each word, so you can look any word up again quickly."),
        ]
    for title, body in blocks:
        c.setFont("NotoJPB", 12.5)
        c.setFillColor(TEAL)
        c.drawString(LEFT, y, title)
        y -= 0.28 * inch
        y = para(c, body, LEFT, y, size=10.5, leading=15.5)
        y -= 0.22 * inch
    emit(c)


def contents(c, page_map):
    band(c, TOP + 0.18 * inch, "Contents")
    y = TOP - 0.6 * inch
    c.setFont("NotoJP", 11)
    for u in UNITS:
        c.setFillColor(DARK)
        c.drawString(LEFT + 0.1 * inch, y, f"Unit {u['no']}")
        c.drawString(LEFT + 1.05 * inch, y, u["title"])
        c.setFillColor(MUTED)
        pg = page_map["unit_start"].get(u["no"], "?") if page_map else "?"
        c.drawRightString(LEFT + CW - 0.1 * inch, y, f"{u['count']} words · p. {pg}")
        y -= 0.27 * inch
    y -= 0.15 * inch
    ss = page_map["section_start"] if page_map else {}
    rs = page_map["review_start"] if page_map else {}
    section_lines = [
        ("Review Test — Units 1–5", rs.get(5, rs.get("5", "?"))),
        ("Review Test — Units 6–10", rs.get(10, rs.get("10", "?"))),
        ("Review Test — Units 11–15", rs.get(15, rs.get("15", "?"))),
        ("Review Test — Units 16–20", rs.get(20, rs.get("20", "?"))),
        ("Answer Key", ss.get("answer_key", "?")),
        ("Index (kana order)", ss.get("index", "?")),
        ("Credits & Sources", ss.get("credits", "?")),
    ]
    for label, pg in section_lines:
        c.setFillColor(DARK)
        c.drawString(LEFT + 0.1 * inch, y, label)
        c.setFillColor(MUTED)
        c.drawRightString(LEFT + CW - 0.1 * inch, y, f"p. {pg}")
        y -= 0.27 * inch
    emit(c)


ENTRY_H = 1.47 * inch


def draw_entry(c, w, x, y_top):
    y = y_top - 0.30 * inch
    wd = draw_ruby_word(c, w["word"], w["reading"], x, y, size=15)
    hx = x + wd + 0.18 * inch
    c.setFont("NotoJP", 10.5)
    c.setFillColor(MUTED)
    c.drawString(hx, y, w["romaji"])
    rw = pdfmetrics.stringWidth(w["romaji"], "NotoJP", 10.5)
    c.setFont("NotoJP", 9)
    c.setFillColor(TEAL)
    c.drawString(hx + rw + 0.15 * inch, y, w["pos"])
    # meaning (+ optional usage note in muted small type on the same line)
    y -= 0.22 * inch
    meaning = "; ".join(w["meanings"])
    c.setFont("NotoJP", 10.5)
    c.setFillColor(DARK)
    c.drawString(x + 0.05 * inch, y, meaning)
    if w.get("note"):
        mw = pdfmetrics.stringWidth(meaning, "NotoJP", 10.5)
        c.setFont("NotoJP", 8.5)
        c.setFillColor(MUTED)
        c.drawString(x + 0.05 * inch + mw + 0.14 * inch, y, w["note"])
    # example
    y -= 0.21 * inch
    c.setFont("NotoJP", 11)
    c.setFillColor(DARK)
    c.drawString(x + 0.05 * inch, y, w["example_ja"])
    y -= 0.165 * inch
    c.setFont("NotoJP", 8.5)
    c.setFillColor(MUTED)
    c.drawString(x + 0.05 * inch, y, w["example_reading"])
    y -= 0.18 * inch
    c.setFont("NotoJP", 9.5)
    c.setFillColor(DARK)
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
    c.setStrokeColor(GUIDE)
    c.line(x, y_top - ENTRY_H + 0.045 * inch, x + CW, y_top - ENTRY_H + 0.045 * inch)
    return y_top - ENTRY_H


def unit_pages(c, unit):
    if unit["no"] not in STATE["unit_start"]:
        STATE["unit_start"][unit["no"]] = STATE["phys"]
    words = by_unit[unit["no"]]
    chunks = [words[i:i + 6] for i in range(0, len(words), 6)]
    for ci, chunk in enumerate(chunks):
        sub = f"{unit['count']} words" if ci == 0 else None
        band(c, TOP + 0.18 * inch, f"Unit {unit['no']} — {unit['title']}", sub)
        y = TOP - 0.45 * inch
        for w in chunk:
            y = draw_entry(c, w, LEFT, y)
        emit(c)


# ------------------------------------------------------------------- quiz
SYNONYM_GROUPS = [
    {"ください", "お願いします"}, {"じゃ", "では", "それでは"},
    {"そちら", "そっち"}, {"あちら", "あっち"}, {"こちら", "こっち", "ここ"},
    {"あそこ", "向こう"}, {"大きい", "大きな"}, {"小さい", "小さな"},
    {"入口", "玄関"}, {"好き", "大好き"}, {"嫌い", "嫌"}, {"りっぱ", "結構"},
    {"どっち", "どちら"}, {"ある", "いる"}, {"する", "やる"},
    {"休み", "夏休み"}, {"すぐ", "すぐに"}, {"少し", "少ない", "ちょっと"},
    {"ふろ", "お風呂"}, {"辞書", "字引"}, {"ゼロ", "零"}, {"取る", "撮る"},
]
PARTNERS = {}
for _g in SYNONYM_GROUPS:
    for _w in _g:
        PARTNERS.setdefault(_w, set()).update(_g - {_w})

STOP_TOKENS = {"to", "a", "an", "the", "of", "for", "in", "on", "at", "or",
               "and", "be", "is", "it", "its", "i", "you", "he", "she"}


def meaning_str(w):
    return "; ".join(w["meanings"])


def mtokens(w):
    toks = set()
    for m in w["meanings"]:
        for t in re.split(r"[^a-z']+", m.lower()):
            if t and t not in STOP_TOKENS:
                toks.add(t)
    return toks


def meaning_overlap(a, b):
    return bool(mtokens(a) & mtokens(b))


USED_PROMPTS = set()
USED_MODE_WORD = set()
USED_DISTRACT_SETS = set()
ANSWER_POS_USED = [0, 0, 0, 0]  # v4.1: book-wide correct-slot balance


def pick_mode(word, preferred):
    # reading questions (mode c) only make sense for words written with
    # kanji; for kana-only words the "reading" is the word itself, so the
    # question would give its own answer away (v2 re-check finding).
    modes = ("a", "b", "c") if not all(is_kana(ch) for ch in word) else ("a", "b")
    for mode in [m for m in [preferred] + [m for m in ("a", "b", "c") if m != preferred]
                 if m in modes]:
        if (mode, word) in USED_MODE_WORD:
            continue
        w = by_word[word]
        if mode == "a":
            prompt = f"What does 「{word}」 mean?"
        elif mode == "b":
            prompt = f"Which word means “{meaning_str(w)}”?"
        else:
            prompt = f"How do you read 「{word}」?"
        if prompt not in USED_PROMPTS:
            USED_MODE_WORD.add((mode, word))
            USED_PROMPTS.add(prompt)
            return mode, prompt
    raise RuntimeError(f"no unique prompt available for {word}")


def make_questions(words_pool, targets, seed, kind):
    rng = random.Random(seed)
    qs = []
    for i, w in enumerate(targets):
        mode, prompt = pick_mode(w["word"], ("a", "b", "c")[i % 3])

        def cand_distractors(pool):
            """Every valid distractor string from pool, in pool order
            (same screening as v3: synonym groups, gloss token overlap,
            JMdict reading validity)."""
            out = []
            if mode == "a":
                correct = meaning_str(w)
                for o in pool:
                    if o["word"] == w["word"]:
                        continue
                    if o["word"] in PARTNERS.get(w["word"], set()):
                        continue
                    if meaning_overlap(o, w):
                        continue
                    s = meaning_str(o)
                    if s != correct and s not in out:
                        out.append(s)
            elif mode == "b":
                for o in pool:
                    if o["word"] == w["word"]:
                        continue
                    if o["word"] in PARTNERS.get(w["word"], set()):
                        continue
                    if meaning_overlap(o, w):
                        continue
                    if o["word"] not in out:
                        out.append(o["word"])
            else:  # mode c: reading
                correct = w["reading"]
                valid = FORM_READINGS.get(w["word"], set()) | {w["reading"]}
                for o in pool:
                    if o["reading"] != correct and o["reading"] not in valid \
                            and o["reading"] not in out:
                        out.append(o["reading"])
            return out

        pool = [o for o in words_pool if o["word"] != w["word"]]
        rng.shuffle(pool)
        cands = cand_distractors(pool)
        if len(cands) < 3:  # widen to the whole book
            extra = [o for o in WORDS if o["word"] != w["word"]]
            rng.shuffle(extra)
            for s in cand_distractors(extra):
                if s not in cands:
                    cands.append(s)
        assert len(cands) >= 3, f"distractor shortage for {w['word']} mode {mode}"
        # v4: every question's distractor SET must be unique in the whole
        # book (v3 collided twice: U13 Q3/Q9 readings, U19 Q1/Q6 glosses).
        # Slide a 3-window over the candidate list until the set is new.
        distract = None
        for start in range(len(cands)):
            window = [cands[(start + j) % len(cands)] for j in range(3)]
            if frozenset(window) not in USED_DISTRACT_SETS:
                distract = window
                break
        assert distract is not None, f"no unique distractor set for {w['word']}"
        USED_DISTRACT_SETS.add(frozenset(distract))
        if mode == "a":
            correct = meaning_str(w)
        elif mode == "b":
            correct = w["word"]
        else:
            correct = w["reading"]
        # v4.1: shuffle the distractors, then place the correct choice in
        # a least-used slot (rng tie-break) so correct answers stay evenly
        # spread over a/b/c/d across the whole book (v4 Unit 14 was 7/10 a).
        rng.shuffle(distract)
        least = min(ANSWER_POS_USED)
        slot = rng.choice([i for i, u in enumerate(ANSWER_POS_USED) if u == least])
        ANSWER_POS_USED[slot] += 1
        choices = distract[:]
        choices.insert(slot, correct)
        qs.append({"prompt": prompt, "choices": choices,
                   "answer": choices.index(correct), "word": w["word"], "mode": mode})
    QUIZ.append({"kind": kind, "seed": seed, "questions": qs})
    return qs


def draw_quiz(c, title, sub, qs, per_col):
    band(c, TOP + 0.18 * inch, title, sub)
    y = TOP - 0.62 * inch
    col_x = [LEFT, LEFT + CW / 2 + 0.1 * inch]
    col_y = [y, y]
    for i, q in enumerate(qs, 1):
        col = 0 if i <= per_col else 1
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
    emit(c)


def quiz_pages(c, unit):
    words = by_unit[unit["no"]]
    rng = random.Random(1000 + unit["no"])
    targets = rng.sample(words, min(10, len(words)))
    qs = make_questions(words, targets, 2000 + unit["no"], f"unit{unit['no']}")
    draw_quiz(c, f"Unit {unit['no']} Quiz", "Choose the best answer", qs, 5)


def review_pages(c, upto):
    if "review" not in STATE["section_start"]:
        STATE["section_start"]["review"] = STATE["phys"]
    STATE["review_start"][upto] = STATE["phys"]
    pool = [w for u in range(upto - 4, upto + 1) for w in by_unit[u]]
    rng = random.Random(3000 + upto)
    targets = rng.sample(pool, 20)
    qs = make_questions(pool, targets, 4000 + upto, f"review{upto}")
    draw_quiz(c, f"Review Test — Units {upto - 4}–{upto}", "20 questions", qs, 10)


def answer_key(c):
    STATE["section_start"]["answer_key"] = STATE["phys"]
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
            emit(c)
            band(c, TOP + 0.18 * inch, "Answer Key (continued)")
            y = TOP - 0.6 * inch
    emit(c)


# ------------------------------------------------------------------- index
GOJUON = "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん"
VOICED = {"が": ("か", 1), "ぎ": ("き", 1), "ぐ": ("く", 1), "げ": ("け", 1), "ご": ("こ", 1),
          "ざ": ("さ", 1), "じ": ("し", 1), "ず": ("す", 1), "ぜ": ("せ", 1), "ぞ": ("そ", 1),
          "だ": ("た", 1), "ぢ": ("ち", 1), "づ": ("つ", 1), "で": ("て", 1), "ど": ("と", 1),
          "ば": ("は", 1), "び": ("ひ", 1), "ぶ": ("ふ", 1), "べ": ("へ", 1), "ぼ": ("ほ", 1),
          "ぱ": ("は", 2), "ぴ": ("ひ", 2), "ぷ": ("ふ", 2), "ぺ": ("へ", 2), "ぽ": ("ほ", 2)}
SMALL = {"ぁ": "あ", "ぃ": "い", "ぅ": "う", "ぇ": "え", "ぉ": "お",
         "ゃ": "や", "ゅ": "ゆ", "ょ": "よ", "っ": "つ", "ゎ": "わ"}


def to_hira(s):
    return "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in s)


def gojuon_key(reading):
    """Standard dictionary order (v4): the primary key is the reading
    with dakuten/handakuten stripped, small kana normalised to full
    size, and the long-vowel mark ー REMOVED; the original reading
    (hiragana-normalised) breaks ties. E.g. コート sorts as こと,
    コーヒー as こひ, ページ as へし, テープレコーダー as てふれこた."""
    h = to_hira(reading)
    primary = []
    for ch in h:
        if ch in VOICED:
            primary.append(VOICED[ch][0])
        elif ch in SMALL:
            primary.append(SMALL[ch])
        elif ch == "ー":
            continue
        else:
            primary.append(ch)
    return ("".join(primary), h)


def index_pages(c):
    STATE["section_start"]["index"] = STATE["phys"]
    entries = sorted(WORDS, key=lambda w: (gojuon_key(w["reading"]), w["word"]))
    per_col = 52
    cols_per_page = 3
    per_page = per_col * cols_per_page
    pages = [entries[i:i + per_page] for i in range(0, len(entries), per_page)]
    for pi, chunk in enumerate(pages):
        band(c, TOP + 0.18 * inch, "Index" if pi == 0 else "Index (continued)",
             "U = unit" if pi == 0 else None)
        y0 = TOP - 0.55 * inch
        if pi == 0:
            # v4.1: state the FULL ordering rule at the head of the index
            # (the v4 wording omitted handakuten, small kana and katakana;
            # the sort itself is unchanged from v4)
            para(c, "Words are listed in Japanese dictionary order (gojuuon), "
                    "with katakana sorted as hiragana. Dakuten and handakuten "
                    "marks are ignored, small kana (っ, ゃ, ゅ, ょ, etc.) are "
                    "treated as full-size, and the long-vowel mark ー is ignored.",
                 LEFT, TOP - 0.52 * inch, size=9, leading=12.5, color=MUTED)
            y0 = TOP - 1.10 * inch
        col_w = CW / cols_per_page
        for ci in range(cols_per_page):
            col = chunk[ci * per_col:(ci + 1) * per_col]
            x = LEFT + ci * col_w
            y = y0
            for w in col:
                # shrink long entries (e.g. テープレコーダー + its reading)
                # so word / reading / unit never touch each other
                size = 8.8
                while size > 6.4:
                    c.setFont("NotoJP", size)
                    ww = pdfmetrics.stringWidth(w["word"], "NotoJP", size)
                    rw = pdfmetrics.stringWidth(w["reading"], "NotoJP", size)
                    uw = pdfmetrics.stringWidth(f"U{w['unit']}", "NotoJP", size)
                    rx = max(1.15 * inch, ww + 0.07 * inch)
                    if rx + rw + 0.06 * inch + uw <= col_w - 0.10 * inch:
                        break
                    size -= 0.4
                c.setFont("NotoJP", size)
                c.setFillColor(DARK)
                c.drawString(x, y, w["word"])
                c.setFillColor(MUTED)
                c.drawString(x + rx, y, w["reading"])
                c.drawRightString(x + col_w - 0.12 * inch, y, f"U{w['unit']}")
                y -= 0.163 * inch
        emit(c)


def credits(c):
    STATE["section_start"]["credits"] = STATE["phys"]
    band(c, TOP + 0.18 * inch, "Credits & Sources")
    y = TOP - 0.6 * inch
    blocks = [
        ("Word list", "Vocabulary selection adapted from the OpenJLPT JLPT N5 word list (community-maintained), licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). This workbook is an adaptation: the words were re-organized into themed units, and all example sentences, translations, and exercises are original to this book. The JLPT publishes no official vocabulary list."),
        ("Readings & meanings", "Readings and meanings were checked against JMdict, © the Electronic Dictionary Research and Development Group (EDRDG), used under the EDRDG Licence (https://www.edrdg.org/edrdg/licence.html). Readings and glosses for every word were cross-checked against JMdict during production."),
        ("Example sentences", "Every example sentence in this book was written for this workbook, using simple beginner-level patterns. No corpus or third-party example sentences are used."),
        ("Sentence readings", "Kana readings for example sentences were generated with SudachiPy / SudachiDict (Apache License 2.0). Every reading was then checked by automated verification against dictionary readings, numeral and counter rules, and the sentence's own verb endings, and corrected wherever those checks found an error."),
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
    emit(c)


def build(out_path, page_map=None):
    global QUIZ, USED_PROMPTS, USED_MODE_WORD, USED_DISTRACT_SETS, ANSWER_POS_USED
    QUIZ = []
    USED_PROMPTS = set()
    USED_MODE_WORD = set()
    USED_DISTRACT_SETS = set()
    ANSWER_POS_USED = [0, 0, 0, 0]
    STATE["phys"] = 0
    STATE["unit_start"] = {}
    STATE["section_start"] = {}
    STATE["review_start"] = {}
    c = canvas.Canvas(out_path, pagesize=letter)
    c.setTitle("JLPT N5 Vocabulary Workbook — 674 Words in 20 Themed Units")
    c.setAuthor("JapanAtlas")
    cover(c)
    howto(c, 1)
    howto(c, 2)
    contents(c, page_map)
    for unit in UNITS:
        unit_pages(c, unit)
        quiz_pages(c, unit)
        if unit["no"] in (5, 10, 15, 20):
            review_pages(c, unit["no"])
    answer_key(c)
    index_pages(c)
    credits(c)
    c.save()
    return {"pages": STATE["phys"], "unit_start": dict(STATE["unit_start"]),
            "section_start": dict(STATE["section_start"]),
            "review_start": dict(STATE["review_start"])}


def main():
    tmp = os.path.join(BASE, "_vocab_v42_pass1.pdf")
    info = build(tmp)                       # pass 1: learn the pagination
    out = os.path.join(BASE, "japanese-vocab-n5-workbook-v4.2.pdf")
    info = build(out, page_map=info)        # pass 2: contents with page numbers
    os.remove(tmp)
    json.dump(QUIZ, open(os.path.join(BASE, "quiz_data_v42.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(info, open(os.path.join(BASE, "generation_info_v42.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("saved", out, "pages:", info["pages"], "(incl. cover)")
    print("unit_start:", info["unit_start"])
    print("section_start:", info["section_start"])


if __name__ == "__main__":
    main()

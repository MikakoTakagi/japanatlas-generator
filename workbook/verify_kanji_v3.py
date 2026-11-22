#!/usr/bin/env python3
"""Verify japanese-kanji-n5-workbook-v3.pdf.

Everything verify_kanji_v2.py checked, adapted to the 103-kanji set,
plus the v3 list checks:
1. Kanji set == KANJIDIC2 jlpt=4 (old Level 4) set of 103, in
   frequency order; 駅・魚・耳 present; 丈・誰・貼・無 absent from
   the whole PDF.
2. Every example word contains its kanji (all 103 x 2 examples).
3. Copy says "103 Kanji" (cover / how-to / chart / answer key /
   credits, with the tanos.co.uk attribution).
Writes a summary to ../hidden_files/VERIFY-KANJI-V3.md and prints PASS/FAIL.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from kanji_data_v3 import KANJI  # noqa: E402
import make_kanji_workbook_v3 as gen  # noqa: E402  (for quiz samples/pairs)

PDF = os.path.join(BASE, "japanese-kanji-n5-workbook-v3.pdf")
FOOTER = "JLPT N5 Kanji Workbook v3"
CHART_PAGES = -(-len(KANJI) // 28)
PRACTICE0 = 2 + CHART_PAGES  # 0-based index of first practice page
ANSWERS_IDX = PRACTICE0 + len(KANJI) + 4  # after 4 quiz pages
CREDIT_IDX = ANSWERS_IDX + 1
doc = pymupdf.open(PDF)
errors = []
notes = []

EXPECTED_PAGES = 2 + CHART_PAGES + len(KANJI) + 2 + 2 + 1 + 1  # cover/howto, chart, practice, RQ, WQ, answers, credit
if doc.page_count != EXPECTED_PAGES:
    errors.append(f"page count {doc.page_count} != expected {EXPECTED_PAGES}")

texts = [doc[i].get_text() for i in range(doc.page_count)]
for i, t in enumerate(texts):
    if len(t.strip()) < 10:
        errors.append(f"page {i + 1}: almost no extractable text")

def flat(t):
    return re.sub(r"\s+", " ", t)

full = flat(" ".join(texts))
by_char = {k["char"]: k for k in KANJI}

# ---- practice pages: indices PRACTICE0 .. PRACTICE0+len(KANJI)-1 ----
for i, k in enumerate(KANJI):
    pno = PRACTICE0 + i  # 0-based
    t = flat(texts[pno])
    need = [f"{k['char']} - {', '.join(k['meanings'])}", "Readings", "ON", "KUN",
            "Stroke order, step by step", "1. Trace the kanji", "2. Write it yourself",
            "Example words", "3. Trace the word", FOOTER,
            f"No. {i + 1} of {len(KANJI)}"]
    need += [f"Step {s}" for s in range(1, k["strokes"] + 1)]
    for ex in k["examples"]:
        need += [ex[0], ex[2]]
    for s in need:
        if flat(s) not in t:
            errors.append(f"practice p{pno + 1} ({k['char']}): missing {s!r}")
    if f"Step {k['strokes'] + 1}" in t:
        errors.append(f"practice p{pno + 1} ({k['char']}): unexpected Step {k['strokes'] + 1}")

# ---- chart pages: every kanji present, and every ON/KUN/Meaning string
# ---- in full (v1 truncated long cells with fit(), clipping text) ----
chart_text = flat(" ".join(texts[2:2 + CHART_PAGES]))
for k in KANJI:
    if k["char"] not in chart_text:
        errors.append(f"chart: kanji {k['char']} not found")
    for field in ("on", "kun", "meanings"):
        s = ", ".join(k[field])
        if s and flat(s) not in chart_text:
            errors.append(f"chart: {k['char']} {field} not shown in full: {s!r}")
notes.append("Chart: all ON/KUN/Meaning strings verified in full (no truncation).")

# ---- v2 data fixes ----
def practice_text(ch):
    i = [j for j, k in enumerate(KANJI) if k["char"] == ch][0]
    return flat(texts[PRACTICE0 + i])

checks_present = [
    ("半分 hanbun - half", "半 gloss fix"),
    ("母親", "母 example word"), ("hahaoya", "母 example romaji"),
    ("saki - ahead", "先 gloss fix"),
    ("en - yen (Japanese currency)", "円 gloss fix"),
    ("genki - healthy; energetic", "気 gloss fix"),
    ("bun - part; share", "分 gloss fix"),
    ("sen'en", "千円 romaji fix"),
    ("はい(る)", "入 KUN addition"),
]
for s, label in checks_present:
    if flat(s) not in full:
        errors.append(f"v2 fix missing ({label}): {s!r}")
checks_absent = [
    "half minute", "伯母さん", "obasan", "ain't", "the future", "senen",
    "Spain", "hopes", "chances", "dividing", "saki - the future",
    "en - circle", "genki - health ",  # trailing space: 'healthy' must not trip this
]
for s in checks_absent:
    if flat(s) in full:
        errors.append(f"v2 fix: old text still present: {s!r}")
if "校 - school" not in practice_text("校"):
    errors.append("校 practice header is not '校 - school'")
if "西 - west" not in practice_text("西"):
    errors.append("西 practice header is not '西 - west'")
if "見 - see" not in practice_text("見"):
    errors.append("見 practice header is not '見 - see'")
if "はい(る)" not in practice_text("入"):
    errors.append("入 practice page does not show はい(る)")
notes.append("Data fixes: all v2 gloss/example/reading fixes verified in the PDF.")

# ---- v3 kanji list checks ----
kd_sets = {}
for ch_el in ET.parse("/tmp/kanjidic2.xml").getroot().findall("character"):
    misc = ch_el.find("misc")
    if misc is not None and misc.findtext("jlpt") == "4":
        kd_sets[ch_el.findtext("literal")] = int(misc.findtext("freq") or 99999)
expected_order = sorted(kd_sets, key=lambda c: kd_sets[c])
if [k["char"] for k in KANJI] != expected_order:
    errors.append("kanji list != KANJIDIC2 jlpt=4 set in frequency order")
for probe in "駅魚耳":
    if probe not in by_char:
        errors.append(f"required kanji missing from list: {probe}")
for probe in "丈誰貼無":
    if probe in by_char:
        errors.append(f"dropped kanji still in list: {probe}")
    if probe in full:
        errors.append(f"dropped kanji still appears in PDF text: {probe}")
for k in KANJI:
    if len(k["examples"]) != 2:
        errors.append(f"{k['char']}: {len(k['examples'])} examples (expected 2)")
    for w, *_ in k["examples"]:
        if k["char"] not in w:
            errors.append(f"{k['char']}: example {w} does not contain the kanji")
notes.append("Kanji list: 103 kanji == KANJIDIC2 jlpt=4 set (frequency order); "
             "駅・魚・耳 in, 丈・誰・貼・無 out; every example word contains its kanji.")

# ---- writing quiz pair for 午 ----
go = by_char["午"]
if gen.quiz_pair(go) != ("noon", "ご"):
    errors.append(f"quiz_pair(午) = {gen.quiz_pair(go)} != ('noon', 'ご')")
if any(k["char"] == "午" for k in gen.WRITING_QUIZ):
    idx = [j for j, k in enumerate(gen.WRITING_QUIZ) if k["char"] == "午"][0]
    qpage = flat(texts[PRACTICE0 + len(KANJI) + 2 + idx // 20])  # writing quiz pages
    for s in ("noon", "ご"):
        if s not in qpage:
            errors.append(f"writing quiz page for 午: missing {s!r}")
    if "うま" in qpage:
        errors.append("writing quiz page for 午: still shows うま")
notes.append("Writing quiz: 午 is paired with (noon, ご).")

# ---- answer key: closing line present and above the footer ----
ans = flat(texts[ANSWERS_IDX])
if "Well done - you can now read and write 103 essential kanji!" not in ans:
    errors.append("answer key: closing 'Well done' line missing/clipped")
page94 = doc[ANSWERS_IDX]
r_well = page94.search_for("Well done")
r_foot = page94.search_for(FOOTER)
if r_well and r_foot and not (r_well[0].y1 < r_foot[0].y0):
    errors.append("answer key: 'Well done' line is not above the footer")
notes.append("Answer key: closing line is on the page, clear of the footer.")

# ---- stroke counts: KanjiVG vs KANJIDIC2 vs data ----
NS = "{http://www.w3.org/2000/svg}"
kd = {}
root = ET.parse("/tmp/kanjidic2.xml").getroot()
for ch in root.findall("character"):
    kd[ch.findtext("literal")] = ch

stroke_mismatch = []
for k in KANJI:
    stem = format(ord(k["char"]), "05x")
    sroot = ET.parse(os.path.join(BASE, "kanjivg", stem + ".svg")).getroot()
    n_svg = 0
    for g in sroot.iter(NS + "g"):
        if g.get("id", "").startswith("kvg:StrokePaths"):
            n_svg = len(list(g.iter(NS + "path")))
    n_kd = int(kd[k["char"]].find("misc").findtext("stroke_count"))
    if not (n_svg == n_kd == k["strokes"]):
        stroke_mismatch.append((k["char"], n_svg, n_kd, k["strokes"]))
if stroke_mismatch:
    errors.append(f"stroke count mismatches: {stroke_mismatch}")
notes.append(f"Stroke counts: KanjiVG == KANJIDIC2 == workbook data for all {len(KANJI)} kanji.")

# ---- readings spot check vs KANJIDIC2 (all kanji; sample printed) ----
def kd_readings(ch_el, rtype):
    out = []
    rm = ch_el.find("reading_meaning")
    if rm is not None:
        for r in rm.iter("reading"):
            if r.get("r_type") == rtype:
                out.append(r.text)
    return out

def kun_stem(s):
    return s.replace("(", "").replace(")", "").lstrip("-").rstrip("-")

sample_rows = []
reading_problems = []
for k in KANJI:
    el = kd[k["char"]]
    on_kd = kd_readings(el, "ja_on")
    kun_kd = kd_readings(el, "ja_kun")
    kun_kd_stems = set()
    for x in kun_kd:
        kun_kd_stems.add(x.split(".")[0])
        kun_kd_stems.add(x.replace(".", ""))
    for o in k["on"]:
        if o not in on_kd:
            reading_problems.append(f"{k['char']}: ON {o} not in KANJIDIC2 {on_kd}")
    for ku in k["kun"]:
        stem = kun_stem(ku)
        full_ku = ku.replace("(", "").replace(")", "")
        if stem not in kun_kd_stems and full_ku not in kun_kd_stems:
            reading_problems.append(f"{k['char']}: KUN {ku} (stem {stem}) not in KANJIDIC2 {kun_kd}")
    meanings_kd = []
    rm = el.find("reading_meaning")
    if rm is not None:
        for m in rm.iter("meaning"):
            if m.get("m_lang") in (None, "en"):
                meanings_kd.append(m.text)
    for mean in k["meanings"]:
        if not any(mean.lower() in (mm or "").lower() or (mm or "").lower() in mean.lower()
                   for mm in meanings_kd):
            reading_problems.append(f"{k['char']}: meaning {mean!r} not matched in KANJIDIC2 {meanings_kd[:6]}")
if reading_problems:
    errors += reading_problems[:20]
    notes.append(f"Reading/meaning problems: {len(reading_problems)} (first 20 in errors)")
else:
    notes.append(f"Readings & meanings: all {len(KANJI)} kanji verified against KANJIDIC2 "
                 "(every ON reading, KUN stem and English meaning matched).")
for k in KANJI[::4][:24]:
    sample_rows.append(f"| {k['char']} | {', '.join(k['on'])} | {', '.join(k['kun'])} | "
                       f"{', '.join(k['meanings'])} | {k['strokes']} |")

# ---- quiz / answer key consistency ----
for (_ch, word, _reading, romaji, _eng) in gen.READING_QUIZ:
    if word not in ans or romaji not in ans:
        errors.append(f"answer key: reading quiz item {word}={romaji} missing")
for k in gen.WRITING_QUIZ:
    if k["char"] not in ans:
        errors.append(f"answer key: writing quiz kanji {k['char']} missing")
notes.append(f"Quizzes: {len(gen.READING_QUIZ)} reading + {len(gen.WRITING_QUIZ)} writing items, "
             "all present in the answer key.")

# ---- credit page ----
credit = flat(texts[CREDIT_IDX])
for s in ["KanjiVG", "CC BY-SA 3.0", "OpenJLPT", "CC BY-SA 4.0", "KANJIDIC2", "EDRDG",
          "does not publish an official kanji", "tanos.co.uk", "Jonathan Waller",
          "former JLPT Level 4"]:
    if s not in credit:
        errors.append(f"credit page: missing {s!r}")

# ---- fonts embedded ----
fonts = {}
for i in range(doc.page_count):
    for f in doc.get_page_fonts(i, full=True):
        fonts[f[0]] = f[3]
not_embedded = []
for xref, basefont in fonts.items():
    buf = doc.extract_font(xref)
    if not buf or not buf[1]:
        not_embedded.append(basefont)
if not_embedded:
    errors.append(f"fonts not embedded: {not_embedded}")
notes.append(f"Fonts used: {sorted(set(fonts.values()))}; all embedded: {not not_embedded}.")

# ---- report ----
lines = [
    "# 検証結果 — JLPT N5 Kanji Workbook v3",
    "",
    "- PDF: workbook/japanese-kanji-n5-workbook-v3.pdf",
    f"- ページ数: {doc.page_count}（想定 {EXPECTED_PAGES}）",
    f"- 収録漢字: {len(KANJI)}字（KANJIDIC2 旧4級リスト103字 = tanos系コミュニティリスト）",
    "",
    "## チェック結果",
]
lines += [f"- {n}" for n in notes]
lines += ["", "## スポットチェック（KANJIDIC2照合サンプル21字）", "",
          "| 漢字 | ON | KUN | Meaning | 画数 |", "|---|---|---|---|---|"] + sample_rows
lines += ["", f"## エラー: {len(errors)}件"]
lines += [f"- {e}" for e in errors[:40]]
lines += ["", f"**VERIFY {'FAILED' if errors else 'PASSED'}**"]
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-KANJI-V3.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

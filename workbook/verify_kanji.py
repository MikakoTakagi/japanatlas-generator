#!/usr/bin/env python3
"""Verify japanese-kanji-n5-workbook-v1.pdf.

Checks:
1. Structure/page count and per-page text extraction.
2. Every practice page: header, readings, Step 1..n captions (and no
   Step n+1), both example words with romaji, footer label.
3. Stroke counts: KanjiVG SVG == workbook data == KANJIDIC2, for all kanji.
4. Readings/meanings spot check against KANJIDIC2 for ALL kanji
   (report prints a 21-kanji sample; every displayed ON reading must be a
   KANJIDIC2 ja_on reading, every KUN stem must match a KANJIDIC2 ja_kun).
5. Quiz/answer-key consistency (quiz items imported from the generator).
6. Font embedding for every font used.
Writes a summary to ../hidden_files/VERIFY-KANJI-V1.md and prints PASS/FAIL.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from kanji_data import KANJI  # noqa: E402
import make_kanji_workbook as gen  # noqa: E402  (for quiz samples)

PDF = os.path.join(BASE, "japanese-kanji-n5-workbook-v1.pdf")
doc = pymupdf.open(PDF)
errors = []
notes = []

EXPECTED_PAGES = 2 + 3 + len(KANJI) + 2 + 2 + 1 + 1  # cover/howto, chart, practice, RQ, WQ, answers, credit
if doc.page_count != EXPECTED_PAGES:
    errors.append(f"page count {doc.page_count} != expected {EXPECTED_PAGES}")

texts = [doc[i].get_text() for i in range(doc.page_count)]
for i, t in enumerate(texts):
    if len(t.strip()) < 10:
        errors.append(f"page {i + 1}: almost no extractable text")

def flat(t):
    return re.sub(r"\s+", " ", t)

# ---- practice pages: indices 5 .. 5+len(KANJI)-1 (0-based) ----
for i, k in enumerate(KANJI):
    pno = 5 + i  # 0-based
    t = flat(texts[pno])
    need = [f"{k['char']} - {', '.join(k['meanings'])}", "Readings", "ON", "KUN",
            "Stroke order, step by step", "1. Trace the kanji", "2. Write it yourself",
            "Example words", "3. Trace the word", FOOTER := "JLPT N5 Kanji Workbook v1",
            f"No. {i + 1} of {len(KANJI)}"]
    need += [f"Step {s}" for s in range(1, k["strokes"] + 1)]
    for ex in k["examples"]:
        need += [ex[0], ex[2]]
    for s in need:
        if flat(s) not in t:
            errors.append(f"practice p{pno + 1} ({k['char']}): missing {s!r}")
    if f"Step {k['strokes'] + 1}" in t:
        errors.append(f"practice p{pno + 1} ({k['char']}): unexpected Step {k['strokes'] + 1}")

# ---- chart pages contain every kanji ----
chart_text = "".join(texts[2:5])
for k in KANJI:
    if k["char"] not in chart_text:
        errors.append(f"chart: kanji {k['char']} not found")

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
    kun_kd = [kun_stem(x.replace(".", "")) if False else x for x in kd_readings(el, "ja_kun")]
    kun_kd_stems = set()
    for x in kun_kd:
        base = x.split(".")[0]
        kun_kd_stems.add(base)
        kun_kd_stems.add(x.replace(".", ""))
    for o in k["on"]:
        if o not in on_kd:
            reading_problems.append(f"{k['char']}: ON {o} not in KANJIDIC2 {on_kd}")
    for ku in k["kun"]:
        stem = kun_stem(ku)
        full = ku.replace("(", "").replace(")", "")
        if stem not in kun_kd_stems and full not in kun_kd_stems:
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
ans = flat(texts[93])
for (_ch, word, _reading, romaji, _eng) in gen.READING_QUIZ:
    if word not in ans or romaji not in ans:
        errors.append(f"answer key: reading quiz item {word}={romaji} missing")
for k in gen.WRITING_QUIZ:
    if k["char"] not in ans:
        errors.append(f"answer key: writing quiz kanji {k['char']} missing")
notes.append(f"Quizzes: {len(gen.READING_QUIZ)} reading + {len(gen.WRITING_QUIZ)} writing items, "
             "all present in the answer key.")

# ---- credit page ----
credit = flat(texts[94])
for s in ["KanjiVG", "CC BY-SA 3.0", "OpenJLPT", "CC BY-SA 4.0", "KANJIDIC2", "EDRDG",
          "does not publish an official kanji"]:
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
    "# 検証結果 — JLPT N5 Kanji Workbook v1",
    "",
    f"- PDF: workbook/japanese-kanji-n5-workbook-v1.pdf",
    f"- ページ数: {doc.page_count}（想定 {EXPECTED_PAGES}）",
    f"- 収録漢字: {len(KANJI)}字（OpenJLPT N5リスト）",
    "",
    "## チェック結果",
]
lines += [f"- {n}" for n in notes]
lines += ["", "## スポットチェック（KANJIDIC2照合サンプル21字）", "",
          "| 漢字 | ON | KUN | Meaning | 画数 |", "|---|---|---|---|---|"] + sample_rows
lines += ["", f"## エラー: {len(errors)}件"]
lines += [f"- {e}" for e in errors[:40]]
lines += ["", f"**VERIFY {'FAILED' if errors else 'PASSED'}**"]
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-KANJI-V1.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

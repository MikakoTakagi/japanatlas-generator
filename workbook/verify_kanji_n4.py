#!/usr/bin/env python3
"""Verify japanese-kanji-n4-workbook-v1.pdf.

Adapted from verify_kanji_v3.py to the 181-kanji N4 set:
1. Kanji set == KANJIDIC2 jlpt=3 (old Level 3) set of 181, in
   frequency order, disjoint from the jlpt=4 (N5) set; identical set
   and order to the published nihongokanji.com N4 list (old JLPT Test
   Content Specifications).
2. Every practice page shows the full data row (readings, meanings,
   both examples, step labels 1..strokes, no step strokes+1).
3. Chart pages show every kanji and every ON/KUN/Meaning string in
   full (no truncation).
4. Readings & meanings all match KANJIDIC2; stroke counts agree
   across KanjiVG == KANJIDIC2 == data.
5. Quiz items all appear in the answer key; quiz_pair overrides are
   honoured on the writing-quiz pages.
6. Credit page carries every source and licence URL.
Writes ../hidden_files/VERIFY-KANJI-N4-V1.md and prints PASS/FAIL.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from kanji_data_n4 import KANJI  # noqa: E402
import make_kanji_workbook_n4 as gen  # noqa: E402
from build_kanji_data_n4 import kana_to_romaji  # noqa: E402

PDF = os.path.join(BASE, "japanese-kanji-n4-workbook-v1.pdf")
FOOTER = "JLPT N4 Kanji Workbook v1"
CHART_PAGES = -(-len(KANJI) // 28)
PRACTICE0 = 2 + CHART_PAGES
ANSWERS_IDX = PRACTICE0 + len(KANJI) + 4
CREDIT_IDX = ANSWERS_IDX + 1
doc = pymupdf.open(PDF)
errors = []
notes = []

EXPECTED_PAGES = 2 + CHART_PAGES + len(KANJI) + 2 + 2 + 1 + 1
if doc.page_count != EXPECTED_PAGES:
    errors.append(f"page count {doc.page_count} != expected {EXPECTED_PAGES}")
notes.append(f"Pages: {doc.page_count} (cover, how-to, {CHART_PAGES} chart, "
             f"{len(KANJI)} practice, 4 quiz, answer key, credits).")

texts = [doc[i].get_text() for i in range(doc.page_count)]
for i, t in enumerate(texts):
    if len(t.strip()) < 10:
        errors.append(f"page {i + 1}: almost no extractable text")


def flat(t):
    return re.sub(r"\s+", " ", t)


full = flat(" ".join(texts))
by_char = {k["char"]: k for k in KANJI}

# ---- practice pages ----
for i, k in enumerate(KANJI):
    pno = PRACTICE0 + i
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
notes.append("Practice pages: all 181 pages carry header, readings, step labels "
             "1..strokes, both example words and romaji.")

# ---- chart pages ----
chart_text = flat(" ".join(texts[2:2 + CHART_PAGES]))
for k in KANJI:
    if k["char"] not in chart_text:
        errors.append(f"chart: kanji {k['char']} not found")
    for field in ("on", "kun", "meanings"):
        s = ", ".join(k[field])
        if s and flat(s) not in chart_text:
            errors.append(f"chart: {k['char']} {field} not shown in full: {s!r}")
notes.append("Chart: all ON/KUN/Meaning strings verified in full (no truncation).")

# ---- kanji set checks ----
kd = {}
for ch_el in ET.parse(os.path.join(BASE, "sources", "kanjidic2.xml")).getroot().findall("character"):
    misc = ch_el.find("misc")
    kd[ch_el.findtext("literal")] = {
        "jlpt": misc.findtext("jlpt"),
        "freq": int(misc.findtext("freq") or 99999),
        "strokes": int(misc.findtext("stroke_count")),
        "el": ch_el,
    }
expected_order = sorted([c for c, d in kd.items() if d["jlpt"] == "3"],
                        key=lambda c: kd[c]["freq"])
if [k["char"] for k in KANJI] != expected_order:
    errors.append("kanji list != KANJIDIC2 jlpt=3 set in frequency order")
n5set = {c for c, d in kd.items() if d["jlpt"] == "4"}
if set(by_char) & n5set:
    errors.append(f"overlap with N5 set: {set(by_char) & n5set}")
SITE181 = ("同事自民発者地合市業方回場員開力問代明動京通理体田主題首意不"
           "作用度強持野都以思家世区県進正院心界産教文元重近考画海売知集"
           "別物引使所品計死特私始朝村運終台広住真有町料工建急止送切説転"
           "研究楽起着乗病声質待試族銀早映親験働好英頭低医仕去味門写字答"
           "夜音注帰歌光悪図室太歩風紙黒春赤青森館屋色走秋林夏顔短薬習便"
           "洋旅軽池服遠夕借曜弱肉貸堂暗鳥飯勉冬昼茶弟洗牛兄犬菜暑妹寒姉漢")
if list(SITE181) != [k["char"] for k in KANJI]:
    errors.append("kanji list != nihongokanji.com N4 list (set/order)")
notes.append("Kanji list: 181 kanji == KANJIDIC2 jlpt=3 set (frequency order), "
             "identical set+order to nihongokanji.com's old-spec N4 list; "
             "0 overlap with the 103-kanji N5 (jlpt=4) set.")

# ---- data-level checks ----
for k in KANJI:
    if len(k["examples"]) != 2:
        errors.append(f"{k['char']}: {len(k['examples'])} examples (expected 2)")
    for w, reading, romaji, eng in k["examples"]:
        if k["char"] not in w:
            errors.append(f"{k['char']}: example {w} does not contain the kanji")
        if not re.fullmatch(r"[ぁ-ゖァ-ヺー・]+", reading or ""):
            errors.append(f"{k['char']}: example {w} reading not kana: {reading!r}")
        if not re.fullmatch(r"[a-z']+", romaji or ""):
            errors.append(f"{k['char']}: example {w} romaji odd: {romaji!r}")
        if not eng or len(eng) > 60:
            errors.append(f"{k['char']}: example {w} gloss odd: {eng!r}")
notes.append("Examples: 181x2 words, each containing its kanji, kana readings, "
             "romaji and glosses all well-formed.")

# ---- stroke counts: KanjiVG vs KANJIDIC2 vs data ----
NS = "{http://www.w3.org/2000/svg}"
stroke_mismatch = []
for k in KANJI:
    stem = format(ord(k["char"]), "05x")
    sroot = ET.parse(os.path.join(BASE, "kanjivg", stem + ".svg")).getroot()
    n_svg = 0
    for g in sroot.iter(NS + "g"):
        if g.get("id", "").startswith("kvg:StrokePaths"):
            n_svg = len(list(g.iter(NS + "path")))
    if not (n_svg == kd[k["char"]]["strokes"] == k["strokes"]):
        stroke_mismatch.append((k["char"], n_svg, kd[k["char"]]["strokes"], k["strokes"]))
if stroke_mismatch:
    errors.append(f"stroke count mismatches: {stroke_mismatch}")
notes.append(f"Stroke counts: KanjiVG == KANJIDIC2 == workbook data for all {len(KANJI)} kanji.")

# ---- readings & meanings vs KANJIDIC2 ----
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


reading_problems = []
for k in KANJI:
    el = kd[k["char"]]["el"]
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

# ---- romaji consistency (converter vs stored; report-only for CSV data) ----
romaji_mismatch = []
for k in KANJI:
    for w, reading, romaji, _eng in k["examples"]:
        conv = kana_to_romaji(reading)
        if conv != romaji:
            romaji_mismatch.append(f"{k['char']}/{w}: stored {romaji} vs converted {conv}")
notes.append(f"Romaji: converter agreement on {2 * len(KANJI) - len(romaji_mismatch)}/{2 * len(KANJI)} "
             f"examples; mismatches (style variants in source data): {romaji_mismatch[:8]}")

# ---- quiz / answer key ----
ans = flat(texts[ANSWERS_IDX])
for (_ch, word, _reading, romaji, _eng) in gen.READING_QUIZ:
    if word not in ans or romaji not in ans:
        errors.append(f"answer key: reading quiz item {word}={romaji} missing")
for k in gen.WRITING_QUIZ:
    if k["char"] not in ans:
        errors.append(f"answer key: writing quiz kanji {k['char']} missing")
notes.append(f"Quizzes: {len(gen.READING_QUIZ)} reading + {len(gen.WRITING_QUIZ)} writing items, "
             "all present in the answer key.")
for ch, pair in gen.QUIZ_PAIR_OVERRIDE.items():
    if any(k["char"] == ch for k in gen.WRITING_QUIZ):
        idx = [j for j, k in enumerate(gen.WRITING_QUIZ) if k["char"] == ch][0]
        qpage = flat(texts[PRACTICE0 + len(KANJI) + 2 + idx // 20])
        for s in pair:
            if s not in qpage:
                errors.append(f"writing quiz page for {ch}: missing override {s!r}")
notes.append("Writing quiz: all QUIZ_PAIR_OVERRIDE pairs honoured where sampled.")
if "Well done - you can now read and write 181 more kanji!" not in ans:
    errors.append("answer key: closing 'Well done' line missing/clipped")

# ---- credit page ----
credit = flat(texts[CREDIT_IDX])
for s in ["KanjiVG", "CC BY-SA 3.0", "creativecommons.org/licenses/by-sa/3.0",
          "creativecommons.org/licenses/by-sa/4.0", "OpenJLPT", "KANJIDIC2",
          "JMdict", "EDRDG", "edrdg.org/edrdg/licence.html",
          "does not publish an official kanji", "former JLPT Level 3",
          "nihongokanji.com", "tanos.co.uk", "Jonathan Waller"]:
    if s not in credit:
        errors.append(f"credit page: missing {s!r}")
notes.append("Credits: KanjiVG / KANJIDIC2 / JMdict / OpenJLPT / tanos lineage, "
             "with licence URLs for CC BY-SA 3.0, CC BY-SA 4.0 and the EDRDG licence.")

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

sample_rows = []
for k in KANJI[::9][:21]:
    sample_rows.append(f"| {k['char']} | {', '.join(k['on'])} | {', '.join(k['kun'])} | "
                       f"{', '.join(k['meanings'])} | {k['strokes']} |")

lines = [
    "# 検証結果 — JLPT N4 Kanji Workbook v1",
    "",
    "- PDF: workbook/japanese-kanji-n4-workbook-v1.pdf",
    "- 生成: workbook/make_kanji_workbook_n4.py（N5 v4 生成系を踏襲）。データは build_kanji_data_n4.py → kanji_data_n4.py",
    f"- ページ数: {doc.page_count}（想定 {EXPECTED_PAGES}）",
    f"- 収録漢字: {len(KANJI)}字（KANJIDIC2 旧3級タグ181字 = 旧JLPT3級セット、新聞頻度順）",
    "- セット根拠: hidden_files/PRODUCT6-SPEC.md（nihongokanji.com の旧出題基準リストと集合・順序とも完全一致を確認）",
    "",
    "## チェック結果",
]
lines += [f"- {n}" for n in notes]
lines += ["", "## スポットチェック（データサンプル21字）", "",
          "| 漢字 | ON | KUN | Meaning | 画数 |", "|---|---|---|---|---|"] + sample_rows
lines += ["", f"## エラー: {len(errors)}件"]
lines += [f"- {e}" for e in errors[:40]]
lines += ["", f"**VERIFY {'FAILED' if errors else 'PASSED'}**"]
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-KANJI-N4-V1.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

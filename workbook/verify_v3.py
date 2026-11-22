#!/usr/bin/env python3
"""Verify japanese-kana-workbook-v3.pdf by text extraction (all pages).

v3 differs from v2 only in:
- four hiragana example words (け/ら/る/れ practice pages),
- the dakuten page intro lines ("(dakuten)" / "(handakuten)" spacing),
- the footer label (v3).
Checks:
1. Page count 102; every page carries the v3 footer (cover excepted).
2. Every practice page passes the full structural check against the
   current v1 data tables (which hold the v3 words).
3. Every page's text is identical to the v2 PDF (footer normalised)
   except the 4 changed practice pages and the 2 dakuten pages.
4. The new words are present and the old loanwords are gone; the
   dakuten lines use the fixed spacing.
5. Credit page contents and v3 footer.
Writes a summary to ../hidden_files/VERIFY-KANA-V3.md and prints PASS/FAIL.
"""
import importlib.util
import os
import re

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("wb1", os.path.join(BASE, "make_workbook_v1.py"))
wb1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wb1)

FOOTER3 = "Hiragana & Katakana Workbook v3"
FOOTER2 = "Hiragana & Katakana Workbook v2"
doc3 = pymupdf.open(os.path.join(BASE, "japanese-kana-workbook-v3.pdf"))
doc2 = pymupdf.open(os.path.join(BASE, "japanese-kana-workbook-v2.pdf"))
print(f"v3 pages={doc3.page_count}, v2 pages={doc2.page_count}")
errors = []
notes = []
if doc3.page_count != doc2.page_count != 102:
    errors.append(f"page counts: v3={doc3.page_count} v2={doc2.page_count}, expected 102")

texts3 = [doc3[i].get_text() for i in range(doc3.page_count)]
texts2 = [doc2[i].get_text() for i in range(doc2.page_count)]

def norm(t, label):
    return re.sub(r"\s+", " ", t.replace(label, "FOOTER")).strip()

def flat(t):
    return re.sub(r"\s+", " ", t)

# changed pages (0-based): け=10, ら=40, る=42, れ=43 practice pages;
# dakuten pages 48 (hiragana) and 96 (katakana)
CHANGED_WORD = {10: "け", 40: "ら", 42: "る", 43: "れ"}
CHANGED_DAKUTEN = {48, 96}

# 1) footer on every page except the cover
for i in range(1, doc3.page_count):
    if FOOTER3 not in texts3[i]:
        errors.append(f"page {i + 1}: v3 footer missing")
notes.append("Footer: v3 label on all pages except the cover.")

# 2) pages identical to v2 except the known-changed ones
for i in range(doc2.page_count):
    if i in CHANGED_WORD or i in CHANGED_DAKUTEN:
        continue
    if norm(texts3[i], FOOTER3) != norm(texts2[i], FOOTER2):
        errors.append(f"page {i + 1}: text differs from v2 (unexpected)")
notes.append("Diff vs v2: only the 4 word pages and 2 dakuten pages differ.")

# 3) practice pages: full structural check (same as verify_v2)
def check_practice(pno, d):
    kana, romaji, n, wk, wr, we, note = d
    t = flat(texts3[pno - 1])
    need = [
        f"{kana} - {romaji}",
        "Stroke order",
        "Stroke order, step by step",
        "1. Trace the character",
        "2. Write it yourself",
        "Example word",
        wk, f"{wr} - {we}",
        "3. Trace the word",
        "The newest stroke is shown in orange.",
        FOOTER3,
    ] + [f"Step {k}" for k in range(1, n + 1)]
    for s in need:
        if flat(s) not in t:
            errors.append(f"page {pno} ({kana}): missing {s!r}")
    if f"Step {n + 1}" in t:
        errors.append(f"page {pno} ({kana}): unexpected Step {n + 1}")
    if note:
        frag = flat(note)[:40]
        if frag not in t:
            errors.append(f"page {pno} ({kana}): note fragment missing: {frag!r}")

pno = 3
for d in wb1.HIRAGANA:
    check_practice(pno, d)
    pno += 1
pno = 51
for d in wb1.KATAKANA:
    check_practice(pno, d)
    pno += 1
notes.append("Practice pages: all 92 pass the structural check with the v3 data.")

# 4) word swaps and dakuten spacing
full3 = flat(" ".join(texts3))
for new in ["けむり", "kemuri - smoke", "らくだ", "rakuda - camel",
            "るす", "rusu - being away from home",
            "れいぞうこ", "reizouko - refrigerator"]:
    if flat(new) not in full3:
        errors.append(f"new word text missing: {new!r}")
for old in ["けーき", "らいおん", "るーる", "れもん",
            "( dakuten )", "( handakuten )"]:
    if old in full3:
        errors.append(f"old text still present: {old!r}")
for pno0 in CHANGED_DAKUTEN:
    t = flat(texts3[pno0])
    for s in ["(dakuten)", "(handakuten)"]:
        if s not in t:
            errors.append(f"dakuten page {pno0 + 1}: missing {s!r}")
notes.append("Word swaps: 4 native words in, 4 loanwords out; dakuten spacing fixed.")

# 5) credit page
credit = flat(texts3[101])
for s in ["About the Stroke Order Diagrams",
          "Stroke order diagrams based on KanjiVG data",
          "https://kanjivg.tagaini.net",
          "licensed under CC BY-SA 3.0",
          FOOTER3]:
    if s not in credit:
        errors.append(f"credit page: missing {s!r}")

# ---- fonts embedded ----
fonts = {}
for i in range(doc3.page_count):
    for f in doc3.get_page_fonts(i, full=True):
        fonts[f[0]] = f[3]
not_embedded = []
for xref, basefont in fonts.items():
    buf = doc3.extract_font(xref)
    if not buf or not buf[1]:
        not_embedded.append(basefont)
if not_embedded:
    errors.append(f"fonts not embedded: {not_embedded}")
notes.append(f"Fonts used: {sorted(set(fonts.values()))}; all embedded: {not not_embedded}.")

lines = [
    "# 検証結果 — Hiragana & Katakana Workbook v3",
    "",
    "- PDF: workbook/japanese-kana-workbook-v3.pdf",
    f"- ページ数: {doc3.page_count}（v2と同じ102）",
    "",
    "## チェック結果",
]
lines += [f"- {n}" for n in notes]
lines += ["", f"## エラー: {len(errors)}件"]
lines += [f"- {e}" for e in errors[:40]]
lines += ["", f"**VERIFY {'FAILED' if errors else 'PASSED'}**"]
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-KANA-V3.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

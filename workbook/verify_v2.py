#!/usr/bin/env python3
"""Verify japanese-kana-workbook-v2.pdf by text extraction (all pages).

Checks structure against the v1 data tables and compares every non-practice
page's text with the v1 PDF (identical except the footer label v1 -> v2).
Practice pages are checked for header, section labels, Step 1..n captions,
word panel contents and the v2 footer.
"""
import importlib.util
import os
import re

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("wb1", os.path.join(BASE, "make_workbook_v1.py"))
wb1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wb1)

doc2 = pymupdf.open(os.path.join(BASE, "japanese-kana-workbook-v2.pdf"))
doc1 = pymupdf.open(os.path.join(BASE, "japanese-kana-workbook-v1.pdf"))
print(f"v2 pages={doc2.page_count}, v1 pages={doc1.page_count}")
assert doc2.page_count == doc1.page_count + 1 == 102

texts2 = [doc2[i].get_text() for i in range(doc2.page_count)]
texts1 = [doc1[i].get_text() for i in range(doc1.page_count)]
errors = []


def norm(t):
    return re.sub(r"\s+", " ", t.replace("Hiragana & Katakana Workbook v1", "FOOTER")
                  .replace("Hiragana & Katakana Workbook v2", "FOOTER")).strip()


# practice page indices (0-based): hiragana 2..47, katakana 50..95
practice_idx = set(range(2, 48)) | set(range(50, 96))

# 1) non-practice pages identical to v1 (modulo footer label)
for i in range(doc1.page_count):
    if i in practice_idx:
        continue
    if norm(texts1[i]) != norm(texts2[i]):
        errors.append(f"page {i+1}: non-practice text differs from v1")
        a, b = norm(texts1[i]), norm(texts2[i])
        for j in range(min(len(a), len(b))):
            if a[j] != b[j]:
                print(f"  first diff p{i+1} @{j}: v1=...{a[max(0,j-40):j+40]!r} v2=...{b[max(0,j-40):j+40]!r}")
                break

# 2) practice pages: full structural check
def check_practice(pno, d):
    kana, romaji, n, wk, wr, we, note = d
    t = texts2[pno - 1]
    flat = re.sub(r"\s+", " ", t)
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
        "Hiragana & Katakana Workbook v2",
    ] + [f"Step {k}" for k in range(1, n + 1)]
    for s in need:
        if re.sub(r"\s+", " ", s) not in flat:
            errors.append(f"page {pno} ({kana}): missing {s!r}")
    if f"Step {n + 1}" in flat:
        errors.append(f"page {pno} ({kana}): unexpected Step {n + 1}")
    if note:
        frag = re.sub(r"\s+", " ", note)[:40]
        if frag not in flat:
            errors.append(f"page {pno} ({kana}): note fragment missing: {frag!r}")


pno = 3
for d in wb1.HIRAGANA:
    check_practice(pno, d)
    pno += 1
pno = 51
for d in wb1.KATAKANA:
    check_practice(pno, d)
    pno += 1

# 3) credit page
credit = re.sub(r"\s+", " ", texts2[101])
for s in ["About the Stroke Order Diagrams",
          "Stroke order diagrams based on KanjiVG data",
          "https://kanjivg.tagaini.net",
          "licensed under CC BY-SA 3.0",
          "Hiragana & Katakana Workbook v2"]:
    if s not in credit:
        errors.append(f"credit page: missing {s!r}")

print(f"errors: {len(errors)}")
for e in errors[:30]:
    print(" -", e)
print("VERIFY", "FAILED" if errors else "PASSED")

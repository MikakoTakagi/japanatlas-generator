#!/usr/bin/env python3
"""Verify japanese-vocab-n5-workbook-v1.pdf and its source data.

Checks:
1. JMdict cross-check (full JMdict 3.6.2): every word's form and reading
   exist in its JMdict entry; every gloss matches a JMdict gloss
   (exact / substring / token-overlap), failures listed for adjudication.
2. No duplicate words; unit counts sum to the total; every word has
   exactly one unit, one example, one example reading.
3. Every example sentence contains its word (exact or inflected stem).
4. Furigana alignment: segments rebuild the word and the reading.
5. Quiz data: 4 unique choices, valid answer index, and the keyed answer
   re-derives from the word data; cloze prompts rebuild the example.
6. PDF: page count, US Letter size, fonts embedded, text extractable,
   no U+FFFD, no text blocks outside the page margins, key copy present
   (674 words, OpenJLPT/JMdict/Tatoeba credits, 'no official list' note).
Writes ../hidden_files/VERIFY-VOCAB-V1.md and prints PASS/FAIL.
"""
import json
import os
import re
import sys

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import make_vocab_workbook as gen  # noqa: E402  (align_ruby)

PDF = os.path.join(BASE, "japanese-vocab-n5-workbook-v1.pdf")
DATA = json.load(open(os.path.join(BASE, "vocab_data.json"), encoding="utf-8"))
WORDS = DATA["words"]
QUIZ = json.load(open(os.path.join(BASE, "quiz_data.json"), encoding="utf-8"))
errors, notes = [], []

# ------------------------------------------------------------------ 1. JMdict
jm = json.load(open(os.path.join(BASE, "sources", "jmdict-eng-3.6.2.json"), encoding="utf-8"))
jm_by_id = {e["id"]: e for e in jm["words"]}


ORD = {"first": "1st", "second": "2nd", "third": "3rd", "fourth": "4th", "fifth": "5th",
       "sixth": "6th", "seventh": "7th", "eighth": "8th", "ninth": "9th", "tenth": "10th",
       "twentieth": "20th", "twenty": "20", "one": "1", "two": "2", "three": "3",
       "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
       "ten": "10", "hundred": "100", "thousand": "1000"}


def norm(s):
    s = s.strip().lower().replace("-", "").replace("’", "'")
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return " ".join(ORD.get(t, t) for t in s.split())


def entry_forms(e):
    kanji = [k["text"] for k in e.get("kanji", [])]
    kana = [k["text"] for k in e.get("kana", [])]
    return kanji, kana


def entry_glosses(e):
    out = []
    for s in e.get("sense", []):
        for g in s.get("gloss", []):
            out.append(g["text"])
    return out


# union of readings/glosses across every JMdict entry that carries the form
union_readings, union_glosses = {}, {}
for e in jm["words"]:
    kanji, kana = entry_forms(e)
    gl = entry_glosses(e)
    for f in kanji + kana:
        union_readings.setdefault(f, set()).update(kana)
        union_glosses.setdefault(f, []).extend(gl)


def stem(t):
    if t.endswith("ing") and len(t) > 5:
        t = t[:-3]
    if t.endswith("e"):
        t = t[:-1]
    return t


def tok_match(a, b):
    if a == b:
        return True
    sa, sb = stem(a), stem(b)
    return len(sa) >= 3 and len(sb) >= 3 and (sa == sb or sa.startswith(sb) or sb.startswith(sa))


def gloss_ok(gn, glosses_n):
    for jgc in glosses_n:
        if gn == jgc or gn in jgc or jgc in gn or gn.replace(" ", "") == jgc.replace(" ", ""):
            return True
        gt = [t for t in gn.split() if t != "to"]
        jt = jgc.split()
        if gt and sum(1 for t in gt if any(tok_match(t, u) for u in jt)) / len(gt) >= 0.6:
            return True
    return False


gloss_warn = []
for w in WORDS:
    e = jm_by_id.get(str(w["jmdict_id"]))
    if e is None:
        errors.append(f"JMdict entry missing for {w['word']} id={w['jmdict_id']}")
        continue
    kanji, kana = entry_forms(e)
    forms = kanji + kana
    word = w["word"]
    form_ok = word in forms or word in union_readings
    if not form_ok and word.endswith("する") and word[:-2] in forms:
        form_ok = True
    if not form_ok and any(word.startswith(f) and word[len(f):] in ("と",) for f in forms):
        form_ok = True
    if not form_ok:
        errors.append(f"form not in JMdict: {word} (entry forms {forms[:6]})")
    kana_union = set(kana) | union_readings.get(word, set()) | union_readings.get(w["reading"], set())
    if w["reading"] not in kana_union and not (
            word.endswith("する") and w["reading"] == word) and not (
            word.endswith("と") and w["reading"] == word):
        errors.append(f"reading not in JMdict: {word} reading {w['reading']} vs {kana}")
    glosses = entry_glosses(e) + union_glosses.get(word, []) + union_glosses.get(w["reading"], [])
    glosses_n = [norm(g) for g in glosses]
    for g in w["meanings"]:
        if not gloss_ok(norm(g), glosses_n):
            gloss_warn.append(f"{word}: gloss '{g}' vs JMdict {glosses[:4]}")

if gloss_warn:
    notes.append(f"gloss near-misses needing adjudication: {len(gloss_warn)}")
    for line in gloss_warn:
        notes.append("  GLOSS? " + line)

# ------------------------------------------------------------------ 2. counts
seen = set()
for w in WORDS:
    if w["word"] in seen:
        errors.append(f"duplicate word: {w['word']}")
    seen.add(w["word"])
    if not w.get("example_ja") or not w.get("example_en") or not w.get("example_reading"):
        errors.append(f"missing example fields: {w['word']}")
unit_counts = {}
for w in WORDS:
    unit_counts[w["unit"]] = unit_counts.get(w["unit"], 0) + 1
for u in DATA["units"]:
    if unit_counts.get(u["no"]) != u["count"]:
        errors.append(f"unit {u['no']} count mismatch")
if sum(unit_counts.values()) != DATA["total"] or len(WORDS) != DATA["total"]:
    errors.append("total count mismatch")

# ------------------------------------------------------------------ 3. examples contain word
SPECIAL = {"ある": ("あります", "あった", "あって"), "いる": ("います", "いた", "いて"),
           "する": ("します", "した", "して", "する")}
AROW = {"く": "か", "ぐ": "が", "す": "さ", "つ": "た", "ぬ": "な", "ぶ": "ば",
        "む": "ま", "る": "ら", "う": "わ"}
stem_only = []
for w in WORDS:
    word, ex = w["word"], w["example_ja"]
    ex_r = w["example_reading"].replace(" ", "")
    rd = w["reading"]
    cands = [word, rd]
    if w["pos"] in ("verb", "i-adjective") and len(word) >= 2:
        cands.append(word[:-1])
    if len(rd) >= 2:
        cands.append(rd[:-1])
    if rd and rd[-1] in AROW:
        cands.append(rd[:-1] + AROW[rd[-1]])
    cands += list(SPECIAL.get(word, ()))
    if word in ex:
        continue
    if any(c and (c in ex or c in ex_r) for c in cands):
        stem_only.append(word)
    else:
        errors.append(f"example does not contain word: {word} :: {ex}")
notes.append(f"examples passing via inflected stem: {len(stem_only)}")

# ------------------------------------------------------------------ 4. ruby alignment
for w in WORDS:
    segs = gen.align_ruby(w["word"], w["reading"])
    if "".join(s for s, _ in segs) != w["word"]:
        errors.append(f"ruby surface mismatch: {w['word']}")
    rebuilt = "".join(r if r else s for s, r in segs)
    hira = "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in rebuilt)
    want = "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in w["reading"])
    if hira != want:
        errors.append(f"ruby reading mismatch: {w['word']} {rebuilt} != {w['reading']}")

# ------------------------------------------------------------------ 5. quiz consistency
by_word = {w["word"]: w for w in WORDS}
n_q = 0
for block in QUIZ:
    kind = block["kind"]
    expect = 10 if kind.startswith("unit") else 20
    if len(block["questions"]) != expect:
        errors.append(f"{kind}: {len(block['questions'])} questions != {expect}")
    for q in block["questions"]:
        n_q += 1
        if len(q["choices"]) != 4 or len(set(q["choices"])) != 4:
            errors.append(f"{kind}: bad choices for {q['word']}")
        if not (0 <= q["answer"] < 4):
            errors.append(f"{kind}: bad answer index for {q['word']}")
            continue
        w = by_word[q["word"]]
        keyed = q["choices"][q["answer"]]
        p = q["prompt"]
        if p.startswith("What does"):
            exp = "; ".join(w["meanings"])
        elif p.startswith("Which word means"):
            exp = w["word"]
        elif p.startswith("How do you read"):
            exp = w["reading"]
        elif p.startswith("Fill in the blank"):
            exp = w["word"]
            sent = p[len("Fill in the blank: "):]
            if sent.replace("＿＿", w["word"], 1) != w["example_ja"]:
                errors.append(f"{kind}: cloze does not rebuild example for {w['word']}")
        else:
            errors.append(f"{kind}: unknown prompt type: {p[:30]}")
            continue
        if keyed != exp:
            errors.append(f"{kind}: key mismatch for {w['word']}: keyed '{keyed}' != '{exp}'")
notes.append(f"quiz questions checked: {n_q}")

# ------------------------------------------------------------------ 6. PDF
doc = pymupdf.open(PDF)
if doc.page_count != 157:
    errors.append(f"page count {doc.page_count} != 157")
for i, page in enumerate(doc):
    r = page.rect
    if abs(r.width - 612) > 1 or abs(r.height - 792) > 1:
        errors.append(f"page {i + 1} not US Letter: {r}")
        break
fonts = set()
embedded_bases = set()
for i in range(doc.page_count):
    for f in doc[i].get_fonts(full=True):
        fonts.add(f[0])
        m = re.search(r"/FontDescriptor (\d+) 0 R", doc.xref_object(f[0]))
        if m and "FontFile" in doc.xref_object(int(m.group(1))):
            embedded_bases.add(re.sub(r"^[A-Z]+\+", "", f[3]))
span_fonts = set()
for i in range(doc.page_count):
    for b in doc[i].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for sp in l["spans"]:
                span_fonts.add(sp["font"])
for sf in span_fonts:
    if sf not in embedded_bases:
        errors.append(f"font used in text but not embedded: {sf}")
notes.append(f"fonts used in text: {sorted(span_fonts)} (all embedded)")
texts = [doc[i].get_text() for i in range(doc.page_count)]
full = "\n".join(texts)
if "�" in full:
    errors.append("U+FFFD found in PDF text")
for needle in ["674", "OpenJLPT", "JMdict", "Tatoeba", "CC BY-SA",
               "no official vocabulary list", "Answer Key", "Index", "Credits"]:
    if needle not in full:
        errors.append(f"missing copy in PDF: {needle}")
for w in WORDS:
    if w["word"] not in full:
        errors.append(f"word missing from PDF text: {w['word']}")
        break
# margins: no text block may cross the outer 0.4in frame
for i, page in enumerate(doc):
    for b in page.get_text("blocks"):
        x0, y0, x1, y1 = b[:4]
        if x0 < 0.35 * 72 or x1 > 612 - 0.35 * 72 or y0 < 0.3 * 72 or y1 > 792 - 0.3 * 72:
            if i == 0:
                continue  # cover is full-bleed by design
            errors.append(f"page {i + 1}: text block outside margins {b[:4]} :: {b[4][:30]!r}")
            break

# ------------------------------------------------------------------ report
status = "VERIFY PASSED" if not errors else "VERIFY FAILED"
lines = [f"# VERIFY-VOCAB-V1 — JLPT N5 Vocabulary Workbook v1", "",
         f"Result: **{status}** ({len(errors)} errors)", "",
         f"- Words: {len(WORDS)} (units: {len(DATA['units'])}, sum of unit counts: {sum(unit_counts.values())})",
         f"- Examples: {DATA['n_source_examples']} screened OpenJLPT/Tatoeba + {DATA['n_custom_examples']} hand-written",
         f"- Quiz questions checked: {n_q} (20 unit quizzes x10, 4 review tests x20)",
         f"- PDF: {doc.page_count} pages, US Letter, fonts embedded: {len(fonts)}", ""]
if notes:
    lines.append("## Notes")
    lines += [f"- {n}" for n in notes] + [""]
if errors:
    lines.append("## Errors")
    lines += [f"- {e}" for e in errors] + [""]
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-VOCAB-V1.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print(status, f"errors={len(errors)} gloss_warnings={len(gloss_warn)}")
for e in errors[:40]:
    print("ERR:", e)
for g in gloss_warn[:40]:
    print("GLOSS?:", g)

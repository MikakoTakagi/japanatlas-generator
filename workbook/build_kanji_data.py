#!/usr/bin/env python3
"""Build kanji_data.py for the JLPT N5 Kanji Workbook.

Sources (all CC BY-SA, credited in the workbook's credit page):
- OpenJLPT (CC BY-SA 4.0): N5 kanji list, readings, meanings, example words,
  N5-N3 vocabulary (reading / romaji / English gloss) for example lookup.
  NOTE: OpenJLPT's level assignment derives from community lists
  (Jonathan Waller / tanos.co.uk), not an official JLPT list.
- KANJIDIC2 (CC BY-SA 4.0, EDRDG): stroke counts and reading cross-checks.
- KanjiVG (CC BY-SA 3.0): stroke-order SVGs (downloaded separately).

Output: kanji_data.py with KANJI = [ {char, on, kun, meanings, strokes,
examples: [(word, reading, romaji, english), ...]}, ... ] in OpenJLPT order.
"""
import csv
import json
import os
import re
import xml.etree.ElementTree as ET

OJ = "/tmp/OpenJLPT"
BASE = os.path.dirname(os.path.abspath(__file__))

kanji_list = json.load(open(os.path.join(OJ, "data/json/kanji/n5.json")))

# ---- vocabulary lookup (N5 first, then N4, then N3) ----
vocab = {}
for lv in ("n3", "n4", "n5"):  # later loads win -> N5 has priority
    with open(os.path.join(OJ, f"data/csv/vocab-{lv}.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            vocab[r["word"]] = r
n5_vocab = {}
with open(os.path.join(OJ, "data/csv/vocab-n5.csv"), newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        n5_vocab[r["word"]] = r

# ---- KANJIDIC2 ----
kd = {}
root = ET.parse("/tmp/kanjidic2.xml").getroot()
for ch in root.findall("character"):
    lit = ch.findtext("literal")
    misc = ch.find("misc")
    strokes = int(misc.findtext("stroke_count"))
    on, kun = [], []
    rm = ch.find("reading_meaning")
    if rm is not None:
        for r in rm.iter("reading"):
            if r.get("r_type") == "ja_on":
                on.append(r.text)
            elif r.get("r_type") == "ja_kun":
                kun.append(r.text)
    kd[lit] = {"strokes": strokes, "on": on, "kun": kun}


def fmt_kun(k):
    """KANJIDIC2/OpenJLPT kun format 'た.べる' / '-び' -> display form."""
    k = k.strip()
    if "." in k:
        head, tail = k.split(".", 1)
        k = f"{head}({tail})"
    return k


def pick_examples(k):
    """Pick 2 beginner-friendly example words for kanji entry k."""
    ch = k["character"]
    curated = [w for w in k["words"] if w in vocab]
    extra = [w for w, r in n5_vocab.items()
             if ch in w and w not in curated and len(w) <= 4]
    extra.sort(key=lambda w: (len(w), w))

    def good(w):
        r = vocab[w]
        gloss = r["meanings"].split(";")[0].strip()
        return len(w) <= 4 and len(gloss) <= 42 and r["reading"]

    cand = [w for w in curated if good(w)] + [w for w in extra if good(w)]
    # prefer words where the kanji is not just a counter suffix etc.: keep order,
    # but move single-kanji word (the kanji itself as a word) first if present
    cand.sort(key=lambda w: 0 if w == ch else 1)
    picked = cand[:2]
    out = []
    for w in picked:
        r = vocab[w]
        gloss = r["meanings"].split(";")[0].strip()
        out.append((w, r["reading"], r["romaji"], gloss))
    return out


# Second examples for kanji whose OpenJLPT word lists yield only one
# beginner-friendly hit; readings/glosses follow JMdict (EDRDG).
MANUAL_EXAMPLES = {
    "東": ("東京", "とうきょう", "toukyou", "Tokyo"),
    "円": ("百円", "ひゃくえん", "hyakuen", "one hundred yen"),
    "北": ("北海道", "ほっかいどう", "hokkaidou", "Hokkaido"),
    "川": ("小川", "おがわ", "ogawa", "stream; brook"),
    "千": ("千円", "せんえん", "sen'en", "one thousand yen"),
    "南": ("南口", "みなみぐち", "minamiguchi", "south exit"),
    "貼": ("貼り付ける", "はりつける", "haritsukeru", "to paste; to stick"),
}

KANJI = []
problems = []
for k in kanji_list:
    ch = k["character"]
    d = kd.get(ch)
    if d is None:
        problems.append(f"{ch}: not in KANJIDIC2")
        continue
    if d["strokes"] != k["strokes"]:
        problems.append(f"{ch}: stroke count OpenJLPT={k['strokes']} KANJIDIC2={d['strokes']}")
    ex = pick_examples(k)
    if len(ex) < 2 and ch in MANUAL_EXAMPLES:
        ex.append(MANUAL_EXAMPLES[ch])
    if len(ex) < 2:
        problems.append(f"{ch}: only {len(ex)} example(s): {ex}")
    KANJI.append({
        "char": ch,
        "on": k["onyomi"][:3],
        "kun": [fmt_kun(x) for x in k["kunyomi"][:3]],
        "meanings": [m for m in k["meanings"] if "radical" not in m][:3],
        "strokes": k["strokes"],
        "examples": ex,
    })

# Editorial overrides (v2 workbook fixes, cross-checked by ChatGPT/Claude
# review 2026-11-22 and verified against KANJIDIC2/JMdict):
# - clearer beginner-appropriate glosses, wrong-gloss fixes, and one
#   example-word swap so every example actually contains its kanji.
def _fix_example(k, word, new_tuple=None, new_gloss=None, new_romaji=None):
    out = []
    for ex in k["examples"]:
        if ex[0] == word:
            w, r, rom, g = ex
            if new_tuple is not None:
                ex = new_tuple
            else:
                ex = (w, r, new_romaji if new_romaji is not None else rom,
                      new_gloss if new_gloss is not None else g)
        out.append(ex)
    k["examples"] = out


for _k in KANJI:
    _ch = _k["char"]
    if _ch == "半":
        _fix_example(_k, "半分", new_gloss="half")  # was "half minute"
    elif _ch == "母":
        # 伯母さん (aunt) does not contain 母; use a real 母 word instead.
        _fix_example(_k, "伯母さん",
                     new_tuple=("母親", "ははおや", "hahaoya", "mother"))
    elif _ch == "無":
        _k["meanings"] = [m for m in _k["meanings"] if m != "ain't"]
    elif _ch == "校":
        _k["meanings"] = ["school"]  # drop dictionary senses "exam, printing"
    elif _ch == "西":
        _k["meanings"] = [m for m in _k["meanings"] if m != "Spain"]
    elif _ch == "見":
        _k["meanings"] = [m for m in _k["meanings"]
                          if m not in ("hopes", "chances")]
    elif _ch == "先":
        _fix_example(_k, "先", new_gloss="ahead")  # was "the future"
    elif _ch == "円":
        _fix_example(_k, "円", new_gloss="yen (Japanese currency)")  # was "circle"
    elif _ch == "気":
        _fix_example(_k, "元気", new_gloss="healthy; energetic")  # was "health"
    elif _ch == "分":
        _fix_example(_k, "分", new_gloss="part; share")  # was "dividing"
    elif _ch == "入":
        if "はい(る)" not in _k["kun"]:
            _k["kun"].append("はい(る)")  # matches example 入る はいる; KANJIDIC2 はい.る
    elif _ch == "千":
        _fix_example(_k, "千円", new_romaji="sen'en")  # was "senen"

with open(os.path.join(BASE, "kanji_data.py"), "w", encoding="utf-8") as f:
    f.write('"""Generated by build_kanji_data.py - do not edit by hand.\n')
    f.write("Data: OpenJLPT (CC BY-SA 4.0) + KANJIDIC2 (CC BY-SA 4.0).\n")
    f.write('"""\n')
    f.write("KANJI = ")
    f.write(repr(KANJI))
    f.write("\n")

print(f"kanji: {len(KANJI)}")
print(f"problems: {len(problems)}")
for p in problems:
    print(" -", p)

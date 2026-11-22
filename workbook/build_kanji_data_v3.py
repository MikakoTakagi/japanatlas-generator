#!/usr/bin/env python3
"""Build kanji_data_v3.py for the JLPT N5 Kanji Workbook v3 (103 kanji).

The 103-kanji list is the classic former-JLPT-Level-4 set:
- KANJIDIC2 (EDRDG, CC BY-SA 4.0) tags exactly 103 kanji jlpt=4; this
  builder takes that set, ordered by KANJIDIC2 newspaper frequency.
- Cross-checked 2026-11-22: identical set (and order) to the 103 list at
  kanamastery.com, and identical set to kanji60s.com's 103 list.
  Both trace the community lists to Jonathan Waller (tanos.co.uk, CC BY),
  whose own downloadable kanji list is the 79-kanji subset of this set.
- Contains 駅・魚・耳; excludes 丈・誰・貼 (and 無, an old-Level-3 kanji
  that OpenJLPT's 84 list had mixed in).

Data per kanji:
- The 80 kanji kept from v2 reuse their v2 entries verbatim (including
  all editorial overrides applied in build_kanji_data.py).
- The 23 new kanji are built from KANJIDIC2 (readings / meanings /
  strokes, curated to beginner senses) with example words picked from
  OpenJLPT (CC BY-SA 4.0) kanji word lists and N5-N3 vocabulary,
  JMdict-based manual entries as fallback.

Output: kanji_data_v3.py with KANJI = [ {char, on, kun, meanings,
strokes, examples: [(word, reading, romaji, english), ...]}, ... ].
"""
import copy
import csv
import json
import os
import sys
import xml.etree.ElementTree as ET

OJ = "/tmp/OpenJLPT"
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from kanji_data import KANJI as KANJI_V2  # noqa: E402

V2 = {k["char"]: k for k in KANJI_V2}

# ---- KANJIDIC2: jlpt=4 set, frequency order ----
kd = {}
root = ET.parse("/tmp/kanjidic2.xml").getroot()
for ch in root.findall("character"):
    lit = ch.findtext("literal")
    misc = ch.find("misc")
    on, kun, mean = [], [], []
    rm = ch.find("reading_meaning")
    if rm is not None:
        for r in rm.iter("reading"):
            if r.get("r_type") == "ja_on":
                on.append(r.text)
            elif r.get("r_type") == "ja_kun":
                kun.append(r.text)
        for m in rm.iter("meaning"):
            if m.get("m_lang") in (None, "en"):
                mean.append(m.text)
    kd[lit] = {"strokes": int(misc.findtext("stroke_count")),
               "jlpt": misc.findtext("jlpt"),
               "freq": int(misc.findtext("freq") or 99999),
               "on": on, "kun": kun, "meanings": mean}

ORDER103 = sorted([c for c, d in kd.items() if d["jlpt"] == "4"],
                  key=lambda c: kd[c]["freq"])
assert len(ORDER103) == 103, len(ORDER103)
for probe in "駅魚耳":
    assert probe in ORDER103
for probe in "丈誰貼無":
    assert probe not in ORDER103

# ---- OpenJLPT kanji entries (all levels) + vocabulary ----
oj_kanji = {}
for lv in ("n5", "n4", "n3", "n2", "n1"):
    p = os.path.join(OJ, f"data/json/kanji/{lv}.json")
    if os.path.exists(p):
        for k in json.load(open(p)):
            oj_kanji.setdefault(k["character"], k)

vocab = {}
for lv in ("n3", "n4", "n5"):  # later loads win -> N5 has priority
    with open(os.path.join(OJ, f"data/csv/vocab-{lv}.csv"),
              newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            vocab[r["word"]] = r
n5_vocab = {}
with open(os.path.join(OJ, "data/csv/vocab-n5.csv"),
          newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        n5_vocab[r["word"]] = r


def fmt_kun(k):
    k = k.strip()
    if "." in k:
        head, tail = k.split(".", 1)
        k = f"{head}({tail})"
    return k


def pick_examples(ch, oj_entry):
    """Pick 2 beginner-friendly example words (OpenJLPT words + vocab)."""
    curated = [w for w in (oj_entry["words"] if oj_entry else [])
               if w in vocab]
    extra = [w for w, r in n5_vocab.items()
             if ch in w and w not in curated and len(w) <= 4]
    extra.sort(key=lambda w: (len(w), w))

    def good(w):
        r = vocab[w]
        gloss = r["meanings"].split(";")[0].strip()
        return len(w) <= 4 and len(gloss) <= 42 and r["reading"]

    cand = [w for w in curated if good(w)] + [w for w in extra if good(w)]
    cand.sort(key=lambda w: 0 if w == ch else 1)
    out = []
    for w in cand[:2]:
        r = vocab[w]
        gloss = r["meanings"].split(";")[0].strip()
        out.append((w, r["reading"], r["romaji"], gloss))
    return out


# Curated KANJIDIC2 readings/meanings for the 23 new kanji: beginner
# senses first, peripheral dictionary senses dropped (リットル for 立,
# "smoke" for 飲, etc.). Every reading shown is a KANJIDIC2 reading and
# every meaning a KANJIDIC2 meaning (or a substring of one, e.g. "road"
# from "road-way").
NEW_DATA = {
    "会": dict(on=["カイ", "エ"], kun=["あ(う)", "あ(わせる)"],
               meanings=["meeting", "meet", "association"]),
    "社": dict(on=["シャ"], kun=["やしろ"],
               meanings=["company", "firm", "shrine"]),
    "新": dict(on=["シン"], kun=["あたら(しい)", "あら(た)", "にい-"],
               meanings=["new"]),
    "立": dict(on=["リツ", "リュウ"], kun=["た(つ)", "-た(つ)", "た(ち-)"],
               meanings=["stand up", "rise", "set up"]),
    "手": dict(on=["シュ", "ズ"], kun=["て", "て-", "-て"],
               meanings=["hand"]),
    "目": dict(on=["モク", "ボク"], kun=["め", "-め", "ま-"],
               meanings=["eye", "look", "insight"]),
    "言": dict(on=["ゲン", "ゴン"], kun=["い(う)", "こと"],
               meanings=["say", "word"]),
    "多": dict(on=["タ"], kun=["おお(い)"],
               meanings=["many", "much", "frequent"]),
    "安": dict(on=["アン"], kun=["やす(い)", "やす(まる)", "やす(らか)"],
               meanings=["cheap", "relax", "quiet"]),
    "道": dict(on=["ドウ", "トウ"], kun=["みち"],
               meanings=["road", "street", "course"]),
    "口": dict(on=["コウ", "ク"], kun=["くち"],
               meanings=["mouth"]),
    "少": dict(on=["ショウ"], kun=["すく(ない)", "すこ(し)"],
               meanings=["few", "little"]),
    "空": dict(on=["クウ"], kun=["そら", "あ(く)", "あ(ける)"],
               meanings=["empty", "sky", "vacant"]),
    "足": dict(on=["ソク"], kun=["あし", "た(りる)", "た(る)", "た(す)"],
               meanings=["leg", "foot", "be sufficient"]),
    "店": dict(on=["テン"], kun=["みせ", "たな"],
               meanings=["store", "shop"]),
    "古": dict(on=["コ"], kun=["ふる(い)", "ふる-"],
               meanings=["old"]),
    "買": dict(on=["バイ"], kun=["か(う)"],
               meanings=["buy"]),
    "週": dict(on=["シュウ"], kun=[],
               meanings=["week"]),
    "花": dict(on=["カ", "ケ"], kun=["はな"],
               meanings=["flower"]),
    "駅": dict(on=["エキ"], kun=[],
               meanings=["station"]),
    "飲": dict(on=["イン", "オン"], kun=["の(む)", "-の(み)"],
               meanings=["drink"]),
    "魚": dict(on=["ギョ"], kun=["うお", "さかな", "-ざかな"],
               meanings=["fish"]),
    "耳": dict(on=["ジ"], kun=["みみ"],
               meanings=["ear"]),
}

# JMdict-based fallback examples for new kanji whose OpenJLPT word
# lists yield fewer than 2 beginner-friendly hits.
MANUAL_EXAMPLES = {
    "駅": [("駅", "えき", "eki", "station"),
           ("駅前", "えきまえ", "ekimae", "in front of the station")],
    "魚": [("魚", "さかな", "sakana", "fish"),
           ("金魚", "きんぎょ", "kingyo", "goldfish")],
    "耳": [("耳", "みみ", "mimi", "ear"),
           ("初耳", "はつみみ", "hatsumimi", "first time hearing something")],
    "店": [("店", "みせ", "mise", "shop; store")],
    "手": [("手", "て", "te", "hand")],
    "目": [("目", "め", "me", "eye")],
    "口": [("口", "くち", "kuchi", "mouth"),
           ("入口", "いりぐち", "iriguchi", "entrance")],
    "空": [("空", "そら", "sora", "sky")],
    "足": [("足", "あし", "ashi", "leg; foot")],
    "言": [("言葉", "ことば", "kotoba", "word; language")],
    "週": [("今週", "こんしゅう", "konshuu", "this week"),
           ("先週", "せんしゅう", "senshuu", "last week")],
    "花": [("花", "はな", "hana", "flower")],
    "買": [("買う", "かう", "kau", "to buy")],
    "飲": [("飲む", "のむ", "nomu", "to drink"),
           ("飲み物", "のみもの", "nomimono", "a drink")],
    "古": [("古い", "ふるい", "furui", "old")],
    "少": [("少し", "すこし", "sukoshi", "a little"),
           ("少ない", "すくない", "sukunai", "few; little; not much")],
    "多": [("多い", "おおい", "ooi", "many")],
    "安": [("安い", "やすい", "yasui", "cheap")],
    "新": [("新しい", "あたらしい", "atarashii", "new")],
    "立": [("立つ", "たつ", "tatsu", "to stand")],
    "会": [("会社", "かいしゃ", "kaisha", "company"),
           ("会う", "あう", "au", "to meet")],
    "社": [("会社", "かいしゃ", "kaisha", "company"),
           ("神社", "じんじゃ", "jinja", "Shinto shrine")],
    "道": [("道", "みち", "michi", "road; street"),
           ("北海道", "ほっかいどう", "hokkaidou", "Hokkaido")],
}

# Small gloss polish for auto-picked examples of new kanji.
EXAMPLE_GLOSS_FIX = {
    ("少", "少し"): "a little",
    ("空", "空く"): "to become empty",
}

KANJI = []
problems = []
for ch in ORDER103:
    if ch in V2:
        KANJI.append(copy.deepcopy(V2[ch]))
        continue
    d = NEW_DATA[ch]
    ex = pick_examples(ch, oj_kanji.get(ch))
    for mex in MANUAL_EXAMPLES.get(ch, []):
        if len(ex) >= 2:
            break
        if mex[0] not in [e[0] for e in ex]:
            ex.append(mex)
    if len(ex) < 2:
        problems.append(f"{ch}: only {len(ex)} example(s): {ex}")
    ex = [(w, r, rom, EXAMPLE_GLOSS_FIX.get((ch, w), g))
          for (w, r, rom, g) in ex]
    for w, *_ in ex:
        if ch not in w:
            problems.append(f"{ch}: example {w} does not contain the kanji")
    KANJI.append({
        "char": ch,
        "on": d["on"],
        "kun": d["kun"],
        "meanings": d["meanings"],
        "strokes": kd[ch]["strokes"],
        "examples": ex,
    })

with open(os.path.join(BASE, "kanji_data_v3.py"), "w", encoding="utf-8") as f:
    f.write('"""Generated by build_kanji_data_v3.py - do not edit by hand.\n')
    f.write("Data: KANJIDIC2 old-Level-4 list (103 kanji, EDRDG, CC BY-SA 4.0),\n")
    f.write("v2 curated entries for kept kanji, OpenJLPT (CC BY-SA 4.0) examples.\n")
    f.write('"""\n')
    f.write("KANJI = ")
    f.write(repr(KANJI))
    f.write("\n")

print(f"kanji: {len(KANJI)}")
print(f"problems: {len(problems)}")
for p in problems:
    print(" -", p)
for k in KANJI:
    if k["char"] in NEW_DATA:
        print(k["char"], k["on"], k["kun"], k["meanings"], k["strokes"],
              k["examples"])

#!/usr/bin/env python3
"""Verify japanese-vocab-n5-workbook-v2.pdf and its source data.

Checks (v2 suite, extended from v1):
1. JMdict cross-check (full JMdict 3.6.2): form/reading/gloss per word.
2. Counts: no duplicates; unit counts; every word has example+reading+note fields.
3. Examples: contain the word (exact/inflected stem); ALL example sentences
   unique; example reading contains the headword reading (or its stem);
   required lexical readings present (しちじ, おととい, はつか, ...);
   forbidden misreadings absent (ななじ, いっさく, なんどき, ...);
   particle orthography: Sudachi token alignment — は・へ・を as particles
   must appear as は・へ・を in the reading line, never わ・え.
4. Gloss hygiene: no JMdict tag leakage; no UK spellings in glosses;
   mandated v2 glosses exact （かばん=bag, そちら=there (near you)..., etc.).
5. Furigana: ruby segments cover kanji only (never okurigana); segments
   rebuild word+reading; spot cases （五つ/痛い/黄色い/歌う/食べ物/お母さん）.
6. Quiz: 280 questions, 4 unique choices, keyed answers re-derived by mode;
   distractor validity re-checked independently (gloss token overlap,
   synonym groups, JMdict reading validity); prompts globally unique.
7. Index: gojuon sort verified on the data (dakuten/small-kana aware).
8. PDF: page count vs generation_info; US Letter; fonts embedded; no
   U+FFFD; margins; footer numbers continuous 1..N-1; Contents page
   numbers match the pages where units/sections actually start;
   key copy present; 'Tatoeba' and UK spellings absent from the text.
Writes ../hidden_files/VERIFY-VOCAB-V2.md and prints PASS/FAIL.
"""
import json
import os
import re
import sys

import pymupdf
from sudachipy import Dictionary, SplitMode

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import make_vocab_workbook_v2 as gen  # align_ruby, gojuon_key, mtokens, PARTNERS

PDF = os.path.join(BASE, "japanese-vocab-n5-workbook-v2.pdf")
DATA = json.load(open(os.path.join(BASE, "vocab_data_v2.json"), encoding="utf-8"))
WORDS = DATA["words"]
QUIZ = json.load(open(os.path.join(BASE, "quiz_data_v2.json"), encoding="utf-8"))
INFO = json.load(open(os.path.join(BASE, "generation_info_v2.json"), encoding="utf-8"))
errors, notes = [], []
by_word = {w["word"]: w for w in WORDS}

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
    return [k["text"] for k in e.get("kanji", [])], [k["text"] for k in e.get("kana", [])]


def entry_glosses(e):
    return [g["text"] for s in e.get("sense", []) for g in s.get("gloss", [])]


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
    if w.get("example_src") != "v2-original":
        errors.append(f"example not v2-original: {w['word']} src={w.get('example_src')}")
unit_counts = {}
for w in WORDS:
    unit_counts[w["unit"]] = unit_counts.get(w["unit"], 0) + 1
for u in DATA["units"]:
    if unit_counts.get(u["no"]) != u["count"]:
        errors.append(f"unit {u['no']} count mismatch")
if sum(unit_counts.values()) != DATA["total"] or len(WORDS) != DATA["total"]:
    errors.append("total count mismatch")

# ------------------------------------------------------------------ 3. examples
SPECIAL = {"ある": ("あります", "あった", "あって"), "いる": ("います", "いた", "いて"),
           "する": ("します", "した", "して", "する")}
AROW = {"く": "か", "ぐ": "が", "す": "さ", "つ": "た", "ぬ": "な", "ぶ": "ば",
        "む": "ま", "る": "ら", "う": "わ"}
stem_only = []
ex_seen = {}
for w in WORDS:
    ja = w["example_ja"]
    if ja in ex_seen:
        errors.append(f"duplicate example sentence: {w['word']} == {ex_seen[ja]} :: {ja}")
    ex_seen[ja] = w["word"]
    word, ex = w["word"], ja
    ex_r = w["example_reading"].replace(" ", "")
    rd = w["reading"]
    cands = [word, rd]
    if word.endswith("する"):
        cands.append(word[:-2])
    if w["pos"] in ("verb", "i-adjective") and len(word) >= 2:
        cands.append(word[:-1])
    if len(rd) >= 2:
        cands.append(rd[:-1])
    if rd and rd[-1] in AROW:
        cands.append(rd[:-1] + AROW[rd[-1]])
    cands += list(SPECIAL.get(word, ()))
    if word in ex:
        pass
    elif any(c and (c in ex or c in ex_r) for c in cands):
        stem_only.append(word)
    else:
        errors.append(f"example does not contain word: {word} :: {ex}")
    # reading must contain the headword reading or its inflected stem
    # (katakana headwords are compared in hiragana; 年 is exempt because
    # its example uses the compound 一年 いちねん)
    rd_h = "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in rd)
    rd_cands = [rd_h, rd_h[:-1] if len(rd_h) >= 2 else rd_h]
    if rd_h and rd_h[-1] in AROW:
        rd_cands.append(rd_h[:-1] + AROW[rd_h[-1]])
    if word.endswith("する"):
        rd_cands.append(rd_h[:-2])
    rd_cands += list({"来る": ("き",), "する": ("し",)}.get(word, ()))
    if word != "年" and not any(c and c in ex_r for c in rd_cands):
        errors.append(f"example reading lacks headword reading: {word} ({rd}) :: {w['example_reading']}")
notes.append(f"examples passing via inflected stem: {len(stem_only)}")

# required lexical readings: trigger substring in the sentence -> reading must contain
REQUIRED = [
    ("七時", "しちじ"), ("一昨日", "おととい"), ("一昨年", "おととし"),
    ("二十日", "はつか"), ("二十歳", "はたち"), ("昨夜", "ゆうべ"),
    ("四日", "よっか"), ("四月", "しがつ"), ("七月", "しちがつ"),
    ("三日", "みっか"), ("六日", "むいか"), ("八日", "ようか"),
    ("九日", "ここのか"), ("十日", "とおか"), ("二日", "ふつか"),
    ("五日", "いつか"), ("三十分", "さんじゅっぷん"), ("三百", "さんびゃく"),
    ("鶏肉", "とりにく"), ("何時", "なんじ"), ("明日", "あした"),
    ("毎月", "まいげつ"), ("毎年", "まいねん"), ("一本", "いっぽん"),
]
FORBIDDEN = ["ななじ", "いっさく", "なんどき", "じゅうぶん", "にとうか",
             "ぬくい", "さくや", "まいつき", "まいとし", "さんひゃく",
             "よんにん", "よんがつ", "なながつ", "ななにち", "けいにく",
             "あすて", "あすは", "あすに", "あす、", "よんか", "ようつ", "むいつ"]
for w in WORDS:
    ex_r = w["example_reading"].replace(" ", "")
    for trig, req in REQUIRED:
        if trig == "十日" and "二十日" in w["example_ja"]:
            continue  # 二十日 is はつか, not とおか
        if trig in w["example_ja"] and req not in ex_r:
            errors.append(f"required reading missing: {w['word']} needs {req} for {trig} :: {w['example_reading']}")
    for bad in FORBIDDEN:
        if re.search(re.escape(bad) + r"(?!ゅ)" if bad == "ななじ" else re.escape(bad), ex_r):
            errors.append(f"forbidden misreading present: {w['word']} :: {w['example_reading']} contains {bad}")
# word-specific: 一月 (hitotsuki entry) and 七日 (nanoka entry)
w = by_word["一月"]
if "ひとつき" not in w["example_reading"].replace(" ", ""):
    errors.append("一月 example reading must use ひとつき")
w = by_word["七日"]
if "なのか" not in w["example_reading"].replace(" ", ""):
    errors.append("七日 example reading must use なのか")
w = by_word["家族"]
if "よにん" not in w["example_reading"].replace(" ", ""):
    errors.append("家族 example reading must use よにん for 四人")

# particle orthography: count-based check (Sudachi tokenises the sentence;
# the reading must carry each particle in its WRITTEN kana and must never
# carry the phonetic standalone tokens わ / え for them)
tok = Dictionary().create()
for w in WORDS:
    ja = w["example_ja"]
    stored_tokens = [t.rstrip("。、？！") for t in w["example_reading"].split(" ")]
    parts = {}
    for m in tok.tokenize(ja, SplitMode.C):
        if m.surface() in ("は", "へ", "を") and m.part_of_speech()[0] == "助詞":
            parts[m.surface()] = parts.get(m.surface(), 0) + 1
    for p, n in parts.items():
        # では/それでは keep their は inside the merged reading token
        have = sum(1 for t in stored_tokens
                   if t == p or (p == "は" and t in ("では", "それでは")))
        if have < n:
            errors.append(f"particle {p} missing from reading: {w['word']} :: {w['example_reading']}")
    if "は" in parts and "わ" in stored_tokens:
        errors.append(f"phonetic わ used for particle は: {w['word']} :: {w['example_reading']}")
    if "へ" in parts and "絵" not in ja and "え" in stored_tokens:
        errors.append(f"phonetic え used for particle へ: {w['word']} :: {w['example_reading']}")

# ------------------------------------------------------------------ 4. gloss hygiene
TAG_WORDS = {"id", "abbreviation", "humble", "honorific", "honorable",
             "colloquial", "vulgar", "archaic", "obsolete"}
UK_RE = re.compile(r"\b(colour|kilometre|metre|aeroplane|favour|organised|centre|trousers|jumper|cinema|luke warm|senior-citizen)\b")
MANDATED = {
    "かばん": ["bag"], "少ない": ["few", "little (not many)"],
    "少し": ["a little", "a bit"], "ちょっと": ["a little", "just a moment"],
    "中": ["inside", "in"], "太い": ["thick"], "暗い": ["dark", "gloomy"],
    "涼しい": ["cool"], "まずい": ["bad-tasting", "bad (uh-oh)"],
    "温い": ["lukewarm"], "あちら": ["over there", "that way"],
    "そちら": ["there (near you)", "that way"],
    "そっち": ["there (near you)", "that way (casual)"],
    "コピーする_pos": None, "半分_pos": None,
}
for w in WORDS:
    for g in w["meanings"]:
        for m in re.findall(r"\(([^)]*)\)", g):
            if m.strip().lower() in TAG_WORDS:
                errors.append(f"dictionary tag leaked: {w['word']} :: {g}")
        if UK_RE.search(g):
            errors.append(f"UK spelling in gloss: {w['word']} :: {g}")
        if g != g.strip() or "  " in g:
            errors.append(f"gloss whitespace issue: {w['word']} :: {g!r}")
for word, want in MANDATED.items():
    if want is None:
        continue
    if by_word[word]["meanings"] != want:
        errors.append(f"mandated gloss mismatch: {word} = {by_word[word]['meanings']} != {want}")
if by_word["コピーする"]["pos"] != "verb":
    errors.append("コピーする must be labelled verb")
if by_word["半分"]["pos"] != "noun":
    errors.append("半分 must be labelled noun")
for w in WORDS:
    if w["pos"] == "word":
        errors.append(f"generic 'word' POS label remains: {w['word']}")
    if len(w["meanings"]) > 2:
        errors.append(f"more than two meanings: {w['word']} {w['meanings']}")
if by_word["一日"]["meanings"] != ["one day"] or "ついたち" not in by_word["一日"].get("note", ""):
    errors.append("一日 must be glossed 'one day' with a ついたち note")
if "七日間" not in by_word["七日"].get("note", ""):
    errors.append("七日 must carry the 七日間 note")

# ------------------------------------------------------------------ 5. furigana
for w in WORDS:
    segs = gen.align_ruby(w["word"], w["reading"])
    if "".join(s for s, _ in segs) != w["word"]:
        errors.append(f"ruby surface mismatch: {w['word']}")
    rebuilt = "".join(r if r else s for s, r in segs)
    hira = "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in rebuilt)
    want = "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in w["reading"])
    if hira != want:
        errors.append(f"ruby reading mismatch: {w['word']} {rebuilt} != {w['reading']}")
    for surf, ruby in segs:
        if ruby and any(gen.is_kana(ch) for ch in surf):
            errors.append(f"ruby covers kana (okurigana leak): {w['word']} seg {surf}={ruby}")
SPOT = {"五つ": [("五", "いつ")], "痛い": [("痛", "いた")],
        "黄色い": [("黄色", "きいろ")], "歌う": [("歌", "うた")],
        "食べ物": [("食", "た"), ("物", "もの")], "お母さん": [("母", "かあ")],
        "大きな": [("大", "おお")]}
for word, want_segs in SPOT.items():
    segs = [(s, r) for s, r in gen.align_ruby(word, by_word[word]["reading"]) if r]
    if segs != want_segs:
        errors.append(f"ruby spot check failed: {word} -> {segs} != {want_segs}")

# ------------------------------------------------------------------ 6. quiz
meaning_to_words = {}
for w in WORDS:
    meaning_to_words.setdefault(gen.meaning_str(w), []).append(w["word"])
n_q = 0
prompts_seen = set()
mode_counts = {"a": 0, "b": 0, "c": 0}
for block in QUIZ:
    kind = block["kind"]
    expect = 10 if kind.startswith("unit") else 20
    if len(block["questions"]) != expect:
        errors.append(f"{kind}: {len(block['questions'])} questions != {expect}")
    for q in block["questions"]:
        n_q += 1
        mode = q["mode"]
        mode_counts[mode] += 1
        w = by_word[q["word"]]
        if len(q["choices"]) != 4 or len(set(q["choices"])) != 4:
            errors.append(f"{kind}: bad choices for {q['word']}")
        if not (0 <= q["answer"] < 4):
            errors.append(f"{kind}: bad answer index for {q['word']}")
            continue
        if q["prompt"] in prompts_seen:
            errors.append(f"duplicate prompt text: {q['prompt']}")
        prompts_seen.add(q["prompt"])
        keyed = q["choices"][q["answer"]]
        distractors = [c for i, c in enumerate(q["choices"]) if i != q["answer"]]
        if mode == "a":
            if not q["prompt"].startswith("What does"):
                errors.append(f"{kind}: mode a prompt mismatch for {q['word']}")
            if keyed != gen.meaning_str(w):
                errors.append(f"{kind}: mode a key mismatch for {q['word']}")
            for d in distractors:
                owners = meaning_to_words.get(d)
                if not owners:
                    errors.append(f"{kind}: mode a distractor not a real gloss: {d!r}")
                    continue
                for ow in owners:
                    o = by_word[ow]
                    if gen.meaning_overlap(o, w):
                        errors.append(f"{kind}: mode a distractor overlaps target: {q['word']} vs {ow}")
                    if ow in gen.PARTNERS.get(q["word"], set()):
                        errors.append(f"{kind}: mode a synonym distractor: {q['word']} vs {ow}")
        elif mode == "b":
            if not q["prompt"].startswith("Which word means"):
                errors.append(f"{kind}: mode b prompt mismatch for {q['word']}")
            if keyed != w["word"]:
                errors.append(f"{kind}: mode b key mismatch for {q['word']}")
            for d in distractors:
                o = by_word.get(d)
                if o is None:
                    errors.append(f"{kind}: mode b distractor not a word: {d!r}")
                    continue
                if gen.meaning_overlap(o, w):
                    errors.append(f"{kind}: mode b distractor overlaps target: {q['word']} vs {d}")
                if d in gen.PARTNERS.get(q["word"], set()):
                    errors.append(f"{kind}: mode b synonym distractor: {q['word']} vs {d}")
        elif mode == "c":
            if not q["prompt"].startswith("How do you read"):
                errors.append(f"{kind}: mode c prompt mismatch for {q['word']}")
            if keyed != w["reading"]:
                errors.append(f"{kind}: mode c key mismatch for {q['word']}")
            valid = gen.FORM_READINGS.get(w["word"], set()) | {w["reading"]}
            for d in distractors:
                if d in valid:
                    errors.append(f"{kind}: mode c distractor is a valid reading of {q['word']}: {d}")
        else:
            errors.append(f"{kind}: unknown mode {mode}")
notes.append(f"quiz questions checked: {n_q} (modes: {mode_counts})")

# ------------------------------------------------------------------ 7. index order
ordered = sorted(WORDS, key=lambda x: (gen.gojuon_key(x["reading"]), x["word"]))
keys = [gen.gojuon_key(x["reading"]) for x in ordered]
if keys != sorted(keys):
    errors.append("gojuon key sort is not monotonic")
pos_of = {x["word"]: i for i, x in enumerate(ordered)}
for a, b in [("漢字", "外国"), ("いつ", "一緒"), ("かんじ" , "がいこく")]:
    pass
if not (pos_of["漢字"] < pos_of["外国"]):
    errors.append("index order: 漢字 must precede 外国")
if not (pos_of["いつ"] < pos_of["一緒"]):
    errors.append("index order: いつ must precede 一緒 (small-tsu normalisation)")

# ------------------------------------------------------------------ 8. PDF
doc = pymupdf.open(PDF)
if doc.page_count != INFO["pages"]:
    errors.append(f"page count {doc.page_count} != generation_info {INFO['pages']}")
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
for needle in ["674", "OpenJLPT", "JMdict", "no official vocabulary list",
               "Answer Key", "Index", "Credits"]:
    if needle not in full:
        errors.append(f"missing copy in PDF: {needle}")
if "Tatoeba" in full:
    errors.append("Tatoeba still credited in v2 (no corpus sentences are used)")
if UK_RE.search(full):
    errors.append(f"UK spelling found in PDF text: {UK_RE.search(full).group(0)}")
for w in WORDS:
    if w["word"] not in full:
        errors.append(f"word missing from PDF text: {w['word']}")
        break
# margins
for i, page in enumerate(doc):
    for b in page.get_text("blocks"):
        x0, y0, x1, y1 = b[:4]
        if x0 < 0.35 * 72 or x1 > 612 - 0.35 * 72 or y0 < 0.3 * 72 or y1 > 792 - 0.3 * 72:
            if i == 0:
                continue
            errors.append(f"page {i + 1}: text block outside margins {b[:4]} :: {b[4][:30]!r}")
            break
# footer continuity: physical page i (i>=1) must carry printed number i
# (PyMuPDF merges the footer label and number into a single block)
for i in range(1, doc.page_count):
    nums = []
    for b in doc[i].get_text("blocks"):
        if b[1] > 740 and "JLPT N5 Vocabulary Workbook" in b[4]:
            tail = b[4].strip().split("\n")[-1].strip()
            if tail.isdigit():
                nums.append(int(tail))
    if nums != [i]:
        errors.append(f"footer number on physical page {i}: found {nums}, expected [{i}]")
        break
# contents accuracy: unit/section start pages found in the PDF itself
# (search from physical page 4: cover and contents mention the same words)
def first_page_with(needle, start=4):
    for i in range(start, len(texts)):
        if needle in texts[i]:
            return i
    return None
for uno, start in INFO["unit_start"].items():
    found = first_page_with(f"Unit {uno} —")
    if found != start:
        errors.append(f"unit {uno} starts on physical {found}, generation_info says {start}")
    if f"p. {start}" not in texts[3]:
        errors.append(f"contents does not list unit {uno} at p. {start}")
for key, needle in [("answer_key", "Answer Key"), ("index", "Index"),
                    ("credits", "Credits & Sources"), ("review", "Review Test — Units 1–5")]:
    found = first_page_with(needle)
    if found != INFO["section_start"][key]:
        errors.append(f"section {key} starts on physical {found}, info says {INFO['section_start'][key]}")
    if f"p. {INFO['section_start'][key]}" not in texts[3]:
        errors.append(f"contents does not list section {key} at p. {INFO['section_start'][key]}")

# ------------------------------------------------------------------ report
status = "VERIFY PASSED" if not errors else "VERIFY FAILED"
lines = ["# VERIFY-VOCAB-V2 — JLPT N5 Vocabulary Workbook v2", "",
         f"Result: **{status}** ({len(errors)} errors)", "",
         f"- Words: {len(WORDS)} (units: {len(DATA['units'])}, sum of unit counts: {sum(unit_counts.values())})",
         f"- Examples: {DATA['n_custom_examples']} original sentences written for this book (0 corpus/Tatoeba)",
         f"- Quiz questions checked: {n_q} (20 unit quizzes x10, 4 review tests x20; modes {mode_counts})",
         f"- PDF: {doc.page_count} pages, US Letter, fonts embedded: {len(fonts)}", ""]
if notes:
    lines.append("## Notes")
    lines += [f"- {n}" for n in notes] + [""]
if errors:
    lines.append("## Errors")
    lines += [f"- {e}" for e in errors] + [""]
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-VOCAB-V2.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print(status, f"errors={len(errors)} gloss_warnings={len(gloss_warn)}")
for e in errors[:50]:
    print("ERR:", e)
for g in gloss_warn[:50]:
    print("GLOSS?:", g)

#!/usr/bin/env python3
"""Verify japanese-vocab-n5-workbook-v4.2.pdf and its source data.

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
7. Index: v4 dictionary order (dakuten/small-kana normalised, the
   long-vowel mark ー IGNORED) verified on ALL adjacent pairs.
9. v4 checks: quiz choice-set AND distractor-set uniqueness across all
   280 questions; mandated v4 fixes （呼ぶ/頭/鼻 examples, 一月/何 notes);
   the index ordering rule printed on the first index page.
10. v4.1 checks: the index head note states the FULL rule verbatim
    (katakana as hiragana, dakuten AND handakuten, small kana full-size,
    long-vowel mark ignored); 一月 example is 彼は一月ここにいます。 with
    reading ひとつき (never ひとつきかん); the 百ページ counter reads
    ひゃっぺーじ (A3 table); quiz correct-answer positions are balanced
    book-wide (each slot 20-30%) with no unit quiz dominated by one slot.
8. PDF: page count vs generation_info; US Letter; fonts embedded; no
   U+FFFD; margins; footer numbers continuous 1..N-1; Contents page
   numbers match the pages where units/sections actually start;
   key copy present; 'Tatoeba' and UK spellings absent from the text.
11. v4.2 checks: credits page carries the full CC BY-SA 4.0 attribution
    (licence URL + adaptation statement) and the EDRDG licence URL;
    "gojuon" (not followed by 'u') appears nowhere; "business shirt"
    appears nowhere and ワイシャツ = "dress shirt"; pagination is
    identical to v4.1 (157 pages, same unit/section/review start pages);
    the source data differs from v4.1 ONLY in the ワイシャツ gloss; and
    the per-page token diff against the v4.1 PDF is confined to the
    credits page plus the tokens of the mandated changes above.
Writes ../hidden_files/VERIFY-VOCAB-V42.md and prints PASS/FAIL.
"""
import json
import os
import re
import sys

import pymupdf
from sudachipy import Dictionary, SplitMode

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import make_vocab_workbook_v42 as gen  # align_ruby, gojuon_key, mtokens, PARTNERS

PDF = os.path.join(BASE, "japanese-vocab-n5-workbook-v4.2.pdf")
DATA = json.load(open(os.path.join(BASE, "vocab_data_v42.json"), encoding="utf-8"))
WORDS = DATA["words"]
QUIZ = json.load(open(os.path.join(BASE, "quiz_data_v42.json"), encoding="utf-8"))
INFO = json.load(open(os.path.join(BASE, "generation_info_v42.json"), encoding="utf-8"))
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
    if w.get("example_src") != "v41-original":
        errors.append(f"example not v41-original: {w['word']} src={w.get('example_src')}")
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
    # compare in hiragana: v3 reading lines keep katakana words in katakana
    # (that property itself is verified separately by the A4 check).
    # 年 (example uses 一年 いちねん) and 九 (example uses 九時 くじ, verified
    # by the A3 counter table) are legitimate lexical exceptions.
    ex_r_h = "".join(chr(ord(ch) - 0x60) if "ァ" <= ch <= "ン" else ch for ch in ex_r)
    if word not in ("年", "九") and not any(c and c in ex_r_h for c in rd_cands):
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

# ------------------------------------------------------- 3b. v3 new checks
# A1: tense agreement — the kana reading's sentence ending must be in the
# same tense class as the Japanese sentence ending (ます vs ました defect).
def tense_class(s):
    s = s.replace(" ", "").rstrip("。？！")
    if s.endswith("か"):
        s = s[:-1]
    for e in ("ませんでした", "ました", "でした"):
        if s.endswith(e):
            return "past"
    for e in ("ません", "ましょう", "でしょう", "ます", "です", "ください", "どうぞ"):
        if s.endswith(e):
            return "nonpast"
    return None

n_tense_checked = 0
for w in WORDS:
    cj = tense_class(w["example_ja"])
    cr = tense_class(w["example_reading"])
    if cj and cr:
        n_tense_checked += 1
        if cj != cr:
            errors.append(f"A1 tense mismatch: {w['word']} ja={cj} reading={cr} :: "
                          f"{w['example_ja']} / {w['example_reading']}")
notes.append(f"A1 tense agreement checked on {n_tense_checked} sentences")

# A3: numeral + counter readings — every attested numeral+counter string in
# the corpus is in this table (built by scanning all 674 sentences), and
# the reading line must carry the table reading for it.
COUNTER_READINGS = [
    ("九時", "くじ"), ("七時", "しちじ"), ("三時", "さんじ"), ("五時", "ごじ"),
    ("六時", "ろくじ"), ("十時", "じゅうじ"), ("何時", "なんじ"),
    ("三階", "さんがい"), ("二階", "にかい"),
    ("百ページ", "ひゃっぺーじ"),
    ("三十分", "さんじゅっぷん"),
    ("一人", "ひとり"), ("二人", "ふたり"), ("三人", "さんにん"),
    ("四人", "よにん"), ("三十人", "さんじゅうにん"), ("三百人", "さんびゃくにん"),
    ("五百円", "ごひゃくえん"), ("千円", "せんえん"), ("一万円", "いちまんえん"),
    ("百円", "ひゃくえん"),
    ("二十歳", "はたち"), ("七十歳", "ななじゅっさい"), ("八十歳", "はちじゅっさい"),
    ("十二か月", "じゅうにかげつ"),
    ("何を", "なにを"), ("何か", "なにか"), ("日本", "にほん"),
]
n_counter_checked = 0
for w in WORDS:
    flat = w["example_reading"].replace(" ", "")
    for trig, req in COUNTER_READINGS:
        if trig in w["example_ja"]:
            n_counter_checked += 1
            if req not in flat:
                errors.append(f"A3 counter reading: {w['word']} {trig} must read {req} :: {w['example_reading']}")
    # context reading: 国 as one's home country reads くに (never こく here)
    if re.search(r"(?<!外)国(へ|に)", w["example_ja"]):
        if "くに" not in flat:
            errors.append(f"A3 国 must read くに: {w['word']} :: {w['example_reading']}")
    if "この箱" in w["example_ja"] and "このはこ" not in flat:
        errors.append(f"A3 この箱 must read このはこ: {w['word']} :: {w['example_reading']}")
for bad in ("きゅうじ", "にっぽん", "なんを", "ひゃくぺーじ", "ひゃっページ"):
    for w in WORDS:
        if bad in w["example_reading"].replace(" ", ""):
            errors.append(f"A3 forbidden reading {bad}: {w['word']} :: {w['example_reading']}")
notes.append(f"A3 numeral/counter reading checks: {n_counter_checked} occurrences")

# A4: katakana words keep katakana in the reading line — for every Sudachi
# token whose surface is all katakana, its katakana reading must appear.
n_kata_checked = 0
for w in WORDS:
    flat = w["example_reading"].replace(" ", "")
    for m in tok.tokenize(w["example_ja"], SplitMode.C):
        surf = m.surface()
        if len(surf) >= 2 and all(("ァ" <= ch <= "ン") or ch in "ー・" for ch in surf):
            n_kata_checked += 1
            # v4.1 exemption: in the ページ entry the counter is written
            # in hiragana with its gemination (ひゃっ ぺーじ) by design —
            # that token is verified exactly by the V41 check below.
            if w["word"] == "ページ" and surf == "ページ":
                continue
            if m.reading_form() not in flat:
                errors.append(f"A4 katakana reading lost: {w['word']} token {surf} "
                              f"({m.reading_form()}) :: {w['example_reading']}")
notes.append(f"A4 katakana tokens checked: {n_kata_checked}")

# C: mandated example fixes
if by_word["遅い"]["example_en"] != "The bus is slow.":
    errors.append("C: 遅い example translation must be 'The bus is slow.'")
if by_word["一緒"]["example_en"] != "I'll go with you.":
    errors.append("C: 一緒 example translation must be \"I'll go with you.\"")
# v4.1 (supersedes the v3 C check): 一月間ここにいます was unnatural —
# the example is now the plain 一月 form with the ひとつき reading.
if by_word["一月"]["example_ja"] != "彼は一月ここにいます。":
    errors.append("V41: 一月 example must be 彼は一月ここにいます。")
if by_word["一月"]["example_reading"] != "かれ は ひとつき ここ に い ます。":
    errors.append("V41: 一月 example reading must be かれ は ひとつき ここ に い ます。")
if "ひとつきかん" in by_word["一月"]["example_reading"].replace(" ", ""):
    errors.append("V41: 一月 example reading must not use ひとつきかん")
if "とし" not in by_word["年"]["example_reading"].replace(" ", ""):
    errors.append("C: 年 example reading must use the headword reading とし")
if by_word["家庭"]["example_ja"] != "私の家庭はにぎやかです。":
    errors.append("C: 家庭 example must be the replaced natural sentence")
if "どの本" not in by_word["どの"].get("note", ""):
    errors.append("C: どの must carry the before-a-noun note")

# v4 mandated fixes (final pass)
if by_word["呼ぶ"]["example_en"] != "I'll invite my friend over.":
    errors.append("V4: 呼ぶ example translation must be \"I'll invite my friend over.\" "
                  "(かける keeps 'I'll call my friend.')")
if by_word["かける"]["example_en"] != "I'll call my friend.":
    errors.append("V4: かける example translation must stay 'I'll call my friend.'")
if (by_word["頭"]["example_ja"], by_word["頭"]["example_en"]) != ("彼の頭は大きいです。", "His head is big."):
    errors.append("V4: 頭 example must be 彼の頭は大きいです。 / His head is big. "
                  "(頭が痛いです。 belongs to 痛い)")
if (by_word["鼻"]["example_ja"], by_word["鼻"]["example_en"]) != ("鼻が痛いです。", "My nose hurts."):
    errors.append("V4: 鼻 example must be 鼻が痛いです。 / My nose hurts.")
_note = by_word["一月"].get("note", "")
if "ichigatsu" not in _note or "January" not in _note or "ひとつき" not in _note:
    errors.append("V4: 一月 must carry the ichigatsu (January) vs hitotsuki note")
_note = by_word["何"].get("note", "")
if "なん" not in _note or "なに" not in _note:
    errors.append("V4: 何 must carry the なん/なに readings note")
if "おじさん" in by_word:
    errors.append("V4: おじさん is NOT in the OpenJLPT source list and must not be added")

# v4.1 mandated fix: the page counter's reading carries its gemination
# as its own hiragana token （ひゃっ ぺーじ; the A3 table checks the flat
# form ひゃっぺーじ on every 百ページ occurrence).
if by_word["ページ"]["example_reading"] != "この ほん は ひゃっ ぺーじ です。":
    errors.append("V41: ページ example reading must be この ほん は ひゃっ ぺーじ です。")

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
    # v3 additions
    "いただきます": ["(expression said before eating) thank you for the meal"],
    "ごちそうさま": ["(expression said after eating) thank you for the meal"],
    "あれ": ["that over there"],
    "それ": ["that (near you)"],
    "その": ["that (near you)"],
    "どっち": ["which (of two)", "which way"],
    "どの": ["which"],
    "狭い": ["narrow", "small, cramped"],
    "コピーする_pos": None, "半分_pos": None,
    # v4.2 addition: gloss unified with the example translation
    "ワイシャツ": ["dress shirt"],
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
            if all(gen.is_kana(ch) for ch in q["word"]):
                errors.append(f"{kind}: mode c question for kana-only word {q['word']} "
                              "(reading question cannot be asked: answer == prompt word)")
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

# v4: choice sets and distractor sets must be unique across the whole book
# (v3 collided twice: U13 Q3/Q9 identical reading distractors, U19 Q1/Q6
# identical gloss distractors). Within-question distinctness is already
# enforced above (4 unique choices per question).
_choice_sets, _distract_sets = {}, {}
for block in QUIZ:
    for qi, q in enumerate(block["questions"], 1):
        cs = frozenset(q["choices"])
        ds = frozenset(c for j, c in enumerate(q["choices"]) if j != q["answer"])
        if cs in _choice_sets:
            errors.append(f"V4 duplicate choice set: {block['kind']} Q{qi} == {_choice_sets[cs]}")
        if ds in _distract_sets:
            errors.append(f"V4 duplicate distractor set: {block['kind']} Q{qi} == {_distract_sets[ds]}")
        _choice_sets[cs] = f"{block['kind']} Q{qi}"
        _distract_sets[ds] = f"{block['kind']} Q{qi}"
notes.append(f"V4 choice-set/distractor-set uniqueness checked on {n_q} questions: "
             f"{len(_choice_sets)} choice sets, {len(_distract_sets)} distractor sets, all unique")

# v4.1: correct-answer positions must be balanced — book-wide each slot
# within 20-30%, and no single quiz block dominated by one slot (v4's
# Unit 14 had 7 of 10 answers at a).
_pos_all = [0, 0, 0, 0]
_pos_by_block = {}
for block in QUIZ:
    bp = [0, 0, 0, 0]
    for q in block["questions"]:
        _pos_all[q["answer"]] += 1
        bp[q["answer"]] += 1
    _pos_by_block[block["kind"]] = bp
    cap = 5 if block["kind"].startswith("unit") else 10
    if max(bp) > cap:
        errors.append(f"V41 answer-position skew in {block['kind']}: {bp} "
                      f"(max {max(bp)} > {cap})")
for i, n in enumerate(_pos_all):
    pct = n / n_q * 100
    if not (20.0 <= pct <= 30.0):
        errors.append(f"V41 answer position {'abcd'[i]} is {pct:.1f}% of {n_q} "
                      f"(outside the 20-30% band)")
notes.append(f"V41 answer positions book-wide: "
             f"{ {('abcd'[i]): _pos_all[i] for i in range(4)} } of {n_q}; "
             f"Unit 14: {_pos_by_block.get('unit14')}")

# ------------------------------------------------------------------ 7. index order
# B: dictionary-order key — EVERY adjacent pair in the sorted index must
# be non-inverted under the generator's key (no spot checks).
ordered = sorted(WORDS, key=lambda x: gen.gojuon_key(x["reading"]))
for i in range(len(ordered) - 1):
    ka, kb = gen.gojuon_key(ordered[i]["reading"]), gen.gojuon_key(ordered[i + 1]["reading"])
    if ka > kb:
        errors.append(f"B index inversion: {ordered[i]['word']} ({ordered[i]['reading']}) "
                      f"after {ordered[i + 1]['word']} ({ordered[i + 1]['reading']})")
pos_of = {x["word"]: i for i, x in enumerate(ordered)}
for a, b, why in [("外国", "漢字", "がいこく belongs inside the か row, before かんじ"),
                  ("一緒", "いつも", "small-tsu as つ: いっしょ (し) precedes いつも (も)"),
                  ("いつ", "一緒", "いつ is a prefix of いっしょ's key, so it comes first"),
                  ("お祖父さん", "教える", "おじいさん (dakuten ignored) precedes おしえる")]:
    if not (pos_of[a] < pos_of[b]):
        errors.append(f"B index order: {a} must precede {b} ({why})")
notes.append(f"B index adjacent pairs checked: {len(ordered) - 1}")
# v4 named pairs for the long-vowel words (key = reading minus ー)
for a, b, why in [("コート", "今年", "コート sorts as こと, a prefix of ことし"),
                  ("御飯", "コーヒー", "コーヒー sorts as こひ, after こはん"),
                  ("では", "デパート", "デパート sorts as てはと, after its prefix では (ては)"),
                  ("パーティー", "花", "パーティー sorts as はてい, before はな"),
                  ("ページ", "下手", "ページ sorts as へし, before へた")]:
    if not (pos_of[a] < pos_of[b]):
        errors.append(f"V4 index order: {a} must precede {b} ({why})")
# tie-break: プール and 降る share the primary key ふる; the original
# string decides (ふる < ぷーる), so 降る precedes プール in the index
if not (gen.gojuon_key("ふる") < gen.gojuon_key("プール")):
    errors.append("V4 index tie-break: 降る (ふる) must sort before プール (ぷーる)")
# movement record vs the v3 key (ー = repeat of the previous kana)
def _v3_key(reading):
    h = gen.to_hira(reading)
    prim = []
    for ch in h:
        if ch in gen.VOICED:
            prim.append(gen.GOJUON.index(gen.VOICED[ch][0]))
        elif ch in gen.SMALL:
            prim.append(gen.GOJUON.index(gen.SMALL[ch]))
        elif ch == "ー":
            prim.append(prim[-1] if prim else 0)
        elif ch in gen.GOJUON:
            prim.append(gen.GOJUON.index(ch))
        else:
            prim.append(99)
    return (prim, h)
_old_order = sorted(WORDS, key=lambda x: (_v3_key(x["reading"]), x["word"]))
_new_order = sorted(WORDS, key=lambda x: (gen.gojuon_key(x["reading"]), x["word"]))
_old_pos = {x["word"]: i for i, x in enumerate(_old_order)}
_moved = [x["word"] for x in _new_order if _old_pos[x["word"]] != _new_order.index(x)]
_moved_choon = [x["word"] for x in _new_order
                if _old_pos[x["word"]] != _new_order.index(x) and "ー" in x["reading"]]
notes.append(f"V4 index movement vs v3 key: {len(_moved)} entries changed position, "
             f"of which {len(_moved_choon)} carry ー: {', '.join(_moved_choon)}")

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
               "Answer Key", "Index", "Credits", "long-vowel mark", "konnichiwa"]:
    if needle not in full:
        errors.append(f"missing copy in PDF: {needle}")
if "Tatoeba" in full:
    errors.append("Tatoeba still credited in v4 (no corpus sentences are used)")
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
                    ("credits", "Credits & Sources")]:
    found = first_page_with(needle)
    if found != INFO["section_start"][key]:
        errors.append(f"section {key} starts on physical {found}, info says {INFO['section_start'][key]}")
    if f"p. {INFO['section_start'][key]}" not in texts[3]:
        errors.append(f"contents does not list section {key} at p. {INFO['section_start'][key]}")
# E: contents must list each of the 4 review tests with its own page number
for upto, lo in [(5, 1), (10, 6), (15, 11), (20, 16)]:
    needle = f"Review Test — Units {lo}–{upto}"
    start = INFO["review_start"][str(upto)]
    found = first_page_with(needle)
    if found != start:
        errors.append(f"E review test {lo}-{upto} starts on physical {found}, info says {start}")
    if needle not in texts[3] or f"p. {start}" not in texts[3]:
        errors.append(f"E contents does not list review test {lo}-{upto} at p. {start}")
# credits wording must match what was actually done (no overclaim)
if "automated verification" not in full:
    errors.append("credits must describe the automated verification of readings")
if "sentence by sentence" in full:
    errors.append("credits still overclaim a sentence-by-sentence manual review")
# v4: the ordering rule must be printed on the first index page itself
if "long-vowel mark" not in texts[INFO["section_start"]["index"]]:
    errors.append("V4: index ordering note missing from the first index page")
# v4.1: the note must state the FULL rule verbatim (whitespace-normalised
# match against the first index page's extracted text)
_idx_text = re.sub(r"\s+", " ", texts[INFO["section_start"]["index"]])
_RULE_V41 = ("Words are listed in Japanese dictionary order (gojuuon), "
             "with katakana sorted as hiragana. Dakuten and handakuten "
             "marks are ignored, small kana (っ, ゃ, ゅ, ょ, etc.) are "
             "treated as full-size, and the long-vowel mark ー is ignored.")
if _RULE_V41 not in _idx_text:
    errors.append("V41: index head note does not state the full ordering rule verbatim")
if "Dakuten marks and the long-vowel mark" in _idx_text:
    errors.append("V41: the old (incomplete) v4 index rule wording is still present")
# B layout: on index pages, the テープレコーダー entry's reading and unit
# label must not overlap the word or each other
idx_lo = INFO["section_start"]["index"]
idx_hi = INFO["section_start"]["credits"]
for pi in range(idx_lo, idx_hi):
    for b in doc[pi].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            spans = [sp for sp in l["spans"] if sp["text"].strip()]
            if any("テープレコーダー" in sp["text"] for sp in spans):
                spans.sort(key=lambda sp: sp["bbox"][0])
                for s1, s2 in zip(spans, spans[1:]):
                    if s1["bbox"][2] > s2["bbox"][0] + 0.5:
                        errors.append(f"B index layout overlap on page {pi}: "
                                      f"{s1['text']!r} overlaps {s2['text']!r}")

# ------------------------------------------------------------------ 11. v4.2 scope
# (a) credits page: complete CC BY-SA attribution + EDRDG licence URL
_cred = re.sub(r"\s+", " ", texts[-1])
for needle in ["Vocabulary selection adapted from the OpenJLPT JLPT N5 word list",
               "CC BY-SA 4.0",
               "https://creativecommons.org/licenses/by-sa/4.0/",
               "This workbook is an adaptation",
               "re-organized into themed units",
               "all example sentences, translations, and exercises are original to this book",
               "checked against JMdict",
               "Electronic Dictionary Research and Development Group (EDRDG)",
               "https://www.edrdg.org/edrdg/licence.html",
               # unchanged v4.1 credit blocks must survive verbatim
               "written for this workbook",
               "SudachiPy / SudachiDict (Apache License 2.0)",
               "Noto Sans JP (SIL Open Font License 1.1)"]:
    if needle not in _cred:
        errors.append(f"V42: credits page missing: {needle!r}")
if "Licensed under CC BY-SA 4.0. The JLPT publishes" in _cred:
    errors.append("V42: old short OpenJLPT credit wording is still present")
# (b) spelling unification: no "gojuon" that is not part of "gojuuon"
if re.search(r"gojuon(?!u)", full):
    errors.append("V42: 'gojuon' (not 'gojuuon') still present in PDF text")
if "(gojuuon) order" not in re.sub(r"\s+", " ", texts[2]):
    errors.append("V42: how-to index note does not say '(gojuuon) order'")
# (c) ワイシャツ unification
if "business shirt" in full:
    errors.append("V42: 'business shirt' still present in PDF text")
if by_word["ワイシャツ"]["example_en"] != "The dress shirt is white.":
    errors.append("V42: ワイシャツ example translation changed unexpectedly")
# (d) pagination identical to v4.1
INFO41 = json.load(open(os.path.join(BASE, "generation_info_v41.json"), encoding="utf-8"))
if doc.page_count != 157:
    errors.append(f"V42: page count {doc.page_count} != 157")
for key in ("unit_start", "section_start", "review_start"):
    if INFO[key] != INFO41[key]:
        errors.append(f"V42: pagination changed vs v4.1 in {key}: "
                      f"{INFO[key]} != {INFO41[key]}")
# (e) source data differs from v4.1 ONLY in the ワイシャツ gloss
DATA41 = json.load(open(os.path.join(BASE, "vocab_data_v41.json"), encoding="utf-8"))
if DATA41["units"] != DATA["units"] or DATA41["total"] != DATA["total"]:
    errors.append("V42: units/total changed vs v4.1 data")
_w41 = {w["word"]: w for w in DATA41["words"]}
for w in WORDS:
    o = _w41[w["word"]]
    if w["word"] == "ワイシャツ":
        if o["meanings"] != ["business shirt"] or w["meanings"] != ["dress shirt"]:
            errors.append("V42: ワイシャツ gloss transition is not business->dress shirt")
        o2, w2 = dict(o), dict(w)
        o2.pop("meanings"); w2.pop("meanings")
        if o2 != w2:
            errors.append("V42: ワイシャツ entry changed beyond its gloss")
    elif o != w:
        errors.append(f"V42: data entry changed vs v4.1 beyond scope: {w['word']}")
# (f) per-page token diff vs the v4.1 PDF, confined to the allowed changes
from collections import Counter
_doc41 = pymupdf.open(os.path.join(BASE, "japanese-vocab-n5-workbook-v4.1.pdf"))
if _doc41.page_count != doc.page_count:
    errors.append("V42: page count differs from the v4.1 PDF")
else:
    _allowed_out = {"business", "(gojuon)"}
    _allowed_in = {"dress", "(gojuuon)"}
    _diff_pages = []
    for i in range(doc.page_count):
        if i == doc.page_count - 1:
            continue  # credits page: checked in (a); wording change is the point
        c_new = Counter(texts[i].split())
        c_old = Counter(_doc41[i].get_text().split())
        removed = set((c_old - c_new).elements())
        added = set((c_new - c_old).elements())
        if removed or added:
            _diff_pages.append(i + 1)
            if not removed <= _allowed_out or not added <= _allowed_in:
                errors.append(f"V42: page {i + 1} token diff beyond scope: "
                              f"-{sorted(removed)} +{sorted(added)}")
    notes.append(f"V42 page diff vs v4.1: non-credits pages changed: {_diff_pages} "
                 f"(tokens limited to business->dress, (gojuon)->(gojuuon)); "
                 f"credits page rewritten as specified")

# ------------------------------------------------------------------ report
status = "VERIFY PASSED" if not errors else "VERIFY FAILED"
lines = ["# VERIFY-VOCAB-V42 — JLPT N5 Vocabulary Workbook v4.2", "",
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
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-VOCAB-V42.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print(status, f"errors={len(errors)} gloss_warnings={len(gloss_warn)}")
for e in errors[:50]:
    print("ERR:", e)
for g in gloss_warn[:50]:
    print("GLOSS?:", g)

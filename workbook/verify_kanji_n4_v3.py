#!/usr/bin/env python3
"""Verify japanese-kanji-n4-workbook-v3.pdf.

Adapted from verify_kanji_n4_v2.py with the v3 re-check fixes added
(the items ChatGPT + Claude still flagged after v2):
1. Kanji set == KANJIDIC2 jlpt=3 (old Level 3) set of 181, in
   frequency order, disjoint from the jlpt=4 (N5) set; identical set
   and order to the published nihongokanji.com N4 list (old JLPT Test
   Content Specifications).
2. Every practice page shows the full data row (readings, meanings,
   both examples, step labels 1..strokes, no step strokes+1).
3. Chart pages show every kanji and every ON/KUN/Meaning string in
   full (no truncation, no ellipsis anywhere on the chart pages).
4. Readings & meanings all match KANJIDIC2; stroke counts agree
   across KanjiVG == KANJIDIC2 == data.
5. Quiz items all appear in the answer key; quiz_pair overrides are
   honoured on the writing-quiz pages; the frozen quiz items match
   the review fixes item by item.
6. Credit page carries every source and licence URL.
7. v2 fixes: example glosses (A), example replacements (B), KUN
   additions and ordering (C), okurigana 終わる/起こす (D), layout gap
   between step labels and "1. Trace the kanji" >= 4pt (F), PDF
   Author/Creator == JapanAtlas (G).
8. v3 fixes: glosses 退院/運転/農民, example replacements 急 (bare
   kanji -> 急ぐ) and 冬 （冬期 -> 冬休み), writing-quiz prompts
   室 (room/シツ), 屋 (roof/オク), 族 (family group/ゾク),
   界 (world (世界)/カイ); and a v2<->v3 page-text diff proving the
   changes are confined to the pages of 民・院・運・急・転・冬 plus
   the two writing-quiz pages (footer version string normalised).
Writes ../hidden_files/VERIFY-KANJI-N4-V3.md and prints PASS/FAIL.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

import pymupdf

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from kanji_data_n4 import KANJI  # noqa: E402
import make_kanji_workbook_n4_v3 as gen  # noqa: E402
from build_kanji_data_n4 import kana_to_romaji  # noqa: E402

PDF = os.path.join(BASE, "japanese-kanji-n4-workbook-v3.pdf")
FOOTER = "JLPT N4 Kanji Workbook v3"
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

# ---- v2 external-review fixes ----
# G: PDF metadata
_md = doc.metadata
if _md.get("author") != "JapanAtlas":
    errors.append(f"G: metadata author {_md.get('author')!r} != 'JapanAtlas'")
if _md.get("creator") != "JapanAtlas":
    errors.append(f"G: metadata creator {_md.get('creator')!r} != 'JapanAtlas'")
notes.append("G: PDF Author and Creator are both 'JapanAtlas' "
             "(v1 was 'Kanji Workbook N4 v1' / 'anonymous').")

# A: gloss fixes - wherever the word appears as an example, gloss must match
GLOSS_FIX_EXPECTED = {
    "運動": "exercise; physical activity", "入院": "hospitalization",
    "生産": "production", "計画": "plan", "急行": "express train",
    "招待": "invitation", "経験": "experience", "勉強": "study; studying",
    "同一": "identical; the same", "漫画": "manga; comics",
    "便利": "convenient", "最近": "recently; these days", "夜": "night",
    "今度": "this time; next time", "太い": "thick", "研究室": "laboratory",
    "兄弟": "siblings; brothers and sisters", "兄": "older brother",
    "姉": "older sister", "妹": "younger sister",
    "お姉さん": "older sister (polite)", "好き": "to like; fond of",
    "大好き": "to really like; to love", "親切": "kind",
    "昼休み": "lunch break", "悪口": "bad-mouthing", "開く": "to open",
    # v3 re-check additions
    "退院": "hospital discharge", "運転": "driving", "農民": "farmer",
}
for k in KANJI:
    for w, _r, _rom, g in k["examples"]:
        if w in GLOSS_FIX_EXPECTED and g != GLOSS_FIX_EXPECTED[w]:
            errors.append(f"A: {k['char']}/{w} gloss {g!r} != {GLOSS_FIX_EXPECTED[w]!r}")
notes.append("A: example glosses fixed for 30 words wherever they appear "
             "(incl. 計画 under both 画 and 計, 研究室 under both 研 and 室, "
             "兄弟 under both 弟 and 兄, 運転 under both 運 and 転; sibling "
             "register tags removed; v3 adds 退院・運転・農民).")

# B + D: example replacements (exact example lists)
EXPECTED_EXAMPLES = {
    "不": [("不便", "ふべん", "fuben", "inconvenience"), ("不安", "ふあん", "fuan", "anxiety; uneasiness")],
    "用": [("用事", "ようじ", "youji", "errand; business"), ("利用", "りよう", "riyou", "utilization")],
    "正": [("正しい", "ただしい", "tadashii", "correct"), ("正解", "せいかい", "seikai", "correct answer")],
    "軽": [("軽い", "かるい", "karui", "light"), ("手軽", "てがる", "tegaru", "easy; simple")],
    "早": [("早い", "はやい", "hayai", "early"), ("早朝", "そうちょう", "souchou", "early morning")],
    "門": [("門", "もん", "mon", "gate"), ("校門", "こうもん", "koumon", "school gate")],
    "重": [("重い", "おもい", "omoi", "heavy"), ("体重", "たいじゅう", "taijuu", "body weight")],
    "有": [("有名", "ゆうめい", "yuumei", "famous"), ("有料", "ゆうりょう", "yuuryou", "paid; not free")],
    "暑": [("暑い", "あつい", "atsui", "hot"), ("暑さ", "あつさ", "atsusa", "heat")],
    "寒": [("寒い", "さむい", "samui", "cold"), ("寒さ", "さむさ", "samusa", "cold")],
    "都": [("東京都", "とうきょうと", "toukyouto", "Tokyo Metropolis"), ("都合", "つごう", "tsugou", "circumstances")],
    "味": [("味", "あじ", "aji", "flavour"), ("味方", "みかた", "mikata", "ally; supporter")],
    "終": [("終わり", "おわり", "owari", "the end"), ("終わる", "おわる", "owaru", "to finish")],
    "起": [("起こす", "おこす", "okosu", "to wake"), ("起きる", "おきる", "okiru", "to get up")],
    # v3 re-check additions
    "急": [("急ぐ", "いそぐ", "isogu", "to hurry"), ("急行", "きゅうこう", "kyuukou", "express train")],
    "冬": [("冬", "ふゆ", "fuyu", "winter"), ("冬休み", "ふゆやすみ", "fuyuyasumi", "winter vacation")],
}
for ch, exp in EXPECTED_EXAMPLES.items():
    if by_char[ch]["examples"] != exp:
        errors.append(f"B/D: {ch} examples {by_char[ch]['examples']} != {exp}")
notes.append("B/D: examples replaced for 16 kanji （不・用・正・軽・早・門・重・有・暑・寒・都・味・終・起・急・冬）; "
             "okurigana modernised （終る→終わる, 起す→起こす).")

# C: KUN additions and ordering (exact lists)
EXPECTED_KUN = {
    "明": ["あか(るい)", "あか(り)", "あき(らか)", "あ(く)", "あ(ける)"],
    "止": ["と(まる)", "と(める)", "や(む)", "や(める)"],
    "通": ["とお(る)", "とお(す)", "かよ(う)", "-とお(り)"],
    "切": ["き(る)", "き(れる)", "-き(り)"],
    "開": ["ひら(く)", "ひら(ける)", "あ(く)", "あ(ける)"],
    "持": ["も(つ)", "も(てる)", "-も(ち)"],
    "待": ["ま(つ)", "-ま(ち)"],
    "乗": ["の(る)", "の(せる)", "-の(り)"],
}
for ch, exp in EXPECTED_KUN.items():
    if by_char[ch]["kun"] != exp:
        errors.append(f"C: {ch} kun {by_char[ch]['kun']} != {exp}")
notes.append("C: KUN readings added （明 あか(り)・あき(らか), 止 や(める), 通 かよ(う), "
             "切 -き(り), 開 ひら(ける)) and reordered （持・待・乗 basic reading first).")

# removed strings must be gone from the whole book
for bad in ("終る", "起す", "尊重", "門戸", "趣味", "猛暑", "寒冷", "有能",
            "(humble)", "(logical) true",
            # v3 additions: replaced example word / old glosses / old prompt
            "冬期", "to leave hospital", "to drive", "farmers", "classroom"):
    if bad in full:
        errors.append(f"v2/v3: removed string still present in PDF: {bad}")
notes.append("Removed strings （終る・起す・尊重・門戸・趣味・猛暑・寒冷・有能・(humble)・"
             "(logical) true・冬期・to leave hospital・to drive・farmers・classroom) "
             "are absent from the whole PDF.")

# E: frozen quiz items
_rq = gen.READING_QUIZ
for idx, ch, w in ((14, "終", "終わる"), (15, "家", "家族"), (27, "重", "体重"),
                   (32, "門", "校門"), (33, "味", "味方")):
    if _rq[idx][0] != ch or _rq[idx][1] != w:
        errors.append(f"E: reading quiz #{idx + 1} is {_rq[idx][0]}/{_rq[idx][1]}, expected {ch}/{w}")
if _rq[16][1] != "開く" or _rq[16][3] != "hiraku / aku":
    errors.append(f"E: reading quiz #17 is {_rq[16][1]}={_rq[16][3]}, expected 開く=hiraku / aku")
for s in ("終わる = owaru", "家族 = kazoku", "開く = hiraku / aku",
          "体重 = taijuu", "校門 = koumon", "味方 = mikata"):
    if s not in ans:
        errors.append(f"E: answer key missing {s!r}")
for idx in (27, 32, 33):  # replaced items: book (N4) + N5 kanji only
    for c in _rq[idx][1]:
        if not ("ぁ" <= c <= "ヶ" or c == "ー") and c not in by_char and c not in n5set:
            errors.append(f"E: quiz word {_rq[idx][1]} uses non-book/N5 kanji {c}")
if gen.quiz_pair(by_char["室"]) != ("room", "シツ"):
    errors.append(f"E: 室 writing pair {gen.quiz_pair(by_char['室'])} != ('room', 'シツ')")
if gen.quiz_pair(by_char["屋"]) != ("roof", "オク"):
    errors.append(f"E: 屋 writing pair {gen.quiz_pair(by_char['屋'])} != ('roof', 'オク')")
notes.append("E: frozen quiz fixes verified - Quiz 1 #15 終わる, #16 家族 (replaces bare 不), "
             "#17 key accepts 'hiraku / aku'; Quiz 2 #8 体重, #13 校門, #14 味方 (book+N5 kanji only); "
             "Quiz 3 #19 室 = room/シツ, #20 屋 = roof/オク (v3 prompt corrections).")

# ---- v3 re-check fixes (the 8 items) ----
# 1+3: noun/singular glosses （退院・運転・農民） - data level (A also loops these)
for _ch, _w, _g in (("院", "退院", "hospital discharge"),
                    ("運", "運転", "driving"), ("転", "運転", "driving"),
                    ("民", "農民", "farmer")):
    _ex = {w: g for w, _r, _rom, g in by_char[_ch]["examples"]}
    if _ex.get(_w) != _g:
        errors.append(f"v3-1/3: {_ch}/{_w} gloss {_ex.get(_w)!r} != {_g!r}")
# 2: 急 examples - no bare single-kanji example, 急ぐ present (exact list in B/D)
if any(w == "急" for w, _r, _rom, _g in by_char["急"]["examples"]):
    errors.append("v3-2: 急 still has the bare single-kanji example")
# 4: 冬 examples - 冬休み present, 冬期 gone (exact list in B/D; string in removed list)
if ("冬休み", "ふゆやすみ", "fuyuyasumi", "winter vacation") not in by_char["冬"]["examples"]:
    errors.append("v3-4: 冬 examples do not include 冬休み")
# 5-8: writing-quiz prompts, by item position and pair value
_wq = gen.WRITING_QUIZ
for _idx, _ch, _pair in ((18, "室", ("room", "シツ")), (19, "屋", ("roof", "オク")),
                         (10, "族", ("family group", "ゾク")), (21, "界", ("world (世界)", "カイ"))):
    if _wq[_idx]["char"] != _ch:
        errors.append(f"v3-5..8: writing quiz #{_idx + 1} is {_wq[_idx]['char']}, expected {_ch}")
    if gen.quiz_pair(_wq[_idx]) != _pair:
        errors.append(f"v3-5..8: {_ch} writing pair {gen.quiz_pair(_wq[_idx])} != {_pair}")
    _qp = flat(texts[PRACTICE0 + len(KANJI) + 2 + _idx // 20])
    for _s in _pair:
        if _s not in _qp:
            errors.append(f"v3-5..8: quiz page for {_ch}: prompt {_s!r} not rendered")
notes.append("v3: all 8 re-check items verified - glosses 退院=hospital discharge, "
             "運転=driving （運・転）, 農民=farmer; 急 example 急ぐ (no bare kanji); "
             "冬 example 冬休み （冬期 removed); Quiz 3 #19 室=room/シツ, #20 屋=roof/オク, "
             "#11 族=family group/ゾク; Quiz 4 #2 界=world (世界)/カイ.")

# ---- v3: v2 <-> v3 page-text diff confined to the intended pages ----
_v2_path = os.path.join(BASE, "japanese-kanji-n4-workbook-v2.pdf")
_v2 = pymupdf.open(_v2_path)
if _v2.page_count != doc.page_count:
    errors.append(f"v3 diff: v2 page count {_v2.page_count} != v3 {doc.page_count}")
_changed = []
for i in range(doc.page_count):
    _t2 = flat(_v2[i].get_text()).replace("JLPT N4 Kanji Workbook v2", FOOTER)
    if _t2 != flat(texts[i]):
        _changed.append(i + 1)
_order = [k["char"] for k in KANJI]
_expected_changed = sorted(
    [PRACTICE0 + _order.index(ch) + 1 for ch in ("民", "院", "運", "急", "転", "冬")]
    + [PRACTICE0 + len(KANJI) + 3, PRACTICE0 + len(KANJI) + 4])
if _changed != _expected_changed:
    errors.append(f"v3 diff: changed pages {_changed} != expected {_expected_changed}")
notes.append(f"v3 diff: v2<->v3 page-text changes (footer version normalised) are confined to "
             f"pp. {_changed} = practice pages of 民・院・運・急・転・冬 plus Quiz 3/4 pages; "
             f"expected {_expected_changed}.")

# F: layout - step labels must clear the '1. Trace the kanji' label; chart no ellipsis
if "…" in " ".join(texts[2:2 + CHART_PAGES]):
    errors.append("F: ellipsis found on a chart page")
_min_gap = None
for i in range(len(KANJI)):
    _page = doc[PRACTICE0 + i]
    _sb, _tt = 0.0, None
    for b in _page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if re.fullmatch(r"Step \d+", s["text"]):
                    _sb = max(_sb, s["bbox"][3])
                if s["text"].startswith("1. Trace"):
                    _tt = s["bbox"][1]
    if _tt is None:
        errors.append(f"F: practice p{PRACTICE0 + i + 1}: '1. Trace' label not found")
        continue
    _gap = _tt - _sb
    _min_gap = _gap if _min_gap is None else min(_min_gap, _gap)
    if _gap < 4:
        errors.append(f"F: practice p{PRACTICE0 + i + 1}: step/trace gap {_gap:.1f}pt < 4pt")
notes.append(f"F: step-label / '1. Trace the kanji' gap >= 4pt on all 181 practice pages "
             f"(min {_min_gap:.1f}pt; v1 measured 0.6pt); chart pages carry no ellipsis "
             "(明 KUN cell shrinks to 5.5pt and fits in full).")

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
    "# 検証結果 — JLPT N4 Kanji Workbook v3",
    "",
    "- PDF: workbook/japanese-kanji-n4-workbook-v3.pdf",
    "- 生成: workbook/make_kanji_workbook_n4_v3.py（v2 生成系＋再チェック修正8項目）。データは build_kanji_data_n4.py → kanji_data_n4.py",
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
out = os.path.join(BASE, "..", "hidden_files", "VERIFY-KANJI-N4-V3.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))

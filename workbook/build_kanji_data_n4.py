#!/usr/bin/env python3
"""Build kanji_data_n4.py for the JLPT N4 Kanji Workbook v1 (181 kanji).

The 181-kanji list is the classic former-JLPT-Level-3 set (the kanji
learners add at N4, beyond the 103 of N5 / former Level 4):
- KANJIDIC2 (EDRDG, CC BY-SA 4.0) tags exactly 181 kanji jlpt=3, with
  zero overlap with the jlpt=4 set; this builder takes that set,
  ordered by KANJIDIC2 newspaper frequency.
- Cross-checked 2026-11-22: identical set AND order to the 181-kanji
  N4 list at nihongokanji.com, which follows the old JLPT Test Content
  Specifications. (Wikibooks' older community list has 178-179; the
  difference is within the usual community-list variance.)
  See hidden_files/PRODUCT6-SPEC.md.

Data per kanji:
- ON readings: first 3 KANJIDIC2 readings.
- KUN readings: NOT a mechanical head-truncation of the dictionary
  list (the N5 deck's external review flagged missing frequent KUN
  readings). Readings attested by real words in the OpenJLPT
  vocabulary (N5/N4/N3 CSVs) or JMdict common entries are ranked
  first; up to 5 are kept.
- Meanings: first 3 KANJIDIC2 English meanings, with manual overrides
  where the dictionary order leads with a peripheral sense.
- Examples: 2 words per kanji from OpenJLPT vocabulary (N4 first,
  then N5, then N3), JMdict common as fallback, each with reading,
  romaji (kana-based Hepburn, same style as the N5 data) and an
  English gloss.

Output: kanji_data_n4.py with KANJI = [ {char, on, kun, meanings,
strokes, examples: [(word, reading, romaji, english), ...]}, ... ].
"""
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "sources")
sys.path.insert(0, BASE)

# ---------------------------------------------------------------- romaji
_DIGRAPH = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "じゃ": "ja", "じゅ": "ju", "じょ": "jo",
    "ぢゃ": "ja", "ぢゅ": "ju", "ぢょ": "jo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぴゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
    "キャ": "kya", "キュ": "kyu", "キョ": "kyo",
    "シャ": "sha", "シュ": "shu", "ショ": "sho",
    "チャ": "cha", "チュ": "chu", "チョ": "cho",
    "ニャ": "nya", "ニュ": "nyu", "ニョ": "nyo",
    "ヒャ": "hya", "ヒュ": "hyu", "ヒョ": "hyo",
    "ミャ": "mya", "ミュ": "myu", "ミョ": "myo",
    "リャ": "rya", "リュ": "ryu", "リョ": "ryo",
    "ギャ": "gya", "ギュ": "gyu", "ギョ": "gyo",
    "ジャ": "ja", "ジュ": "ju", "ジョ": "jo",
    "ビャ": "bya", "ビュ": "byu", "ビョ": "byo",
    "ピャ": "pya", "ピュ": "pyu", "ピョ": "pyo",
}
_SINGLE = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "ゐ": "wi", "ゑ": "we", "を": "wo", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "ゎ": "wa",
    "ア": "a", "イ": "i", "ウ": "u", "エ": "e", "オ": "o",
    "カ": "ka", "キ": "ki", "ク": "ku", "ケ": "ke", "コ": "ko",
    "サ": "sa", "シ": "shi", "ス": "su", "セ": "se", "ソ": "so",
    "タ": "ta", "チ": "chi", "ツ": "tsu", "テ": "te", "ト": "to",
    "ナ": "na", "ニ": "ni", "ヌ": "nu", "ネ": "ne", "ノ": "no",
    "ハ": "ha", "ヒ": "hi", "フ": "fu", "ヘ": "he", "ホ": "ho",
    "マ": "ma", "ミ": "mi", "ム": "mu", "メ": "me", "モ": "mo",
    "ヤ": "ya", "ユ": "yu", "ヨ": "yo",
    "ラ": "ra", "リ": "ri", "ル": "ru", "レ": "re", "ロ": "ro",
    "ワ": "wa", "ヰ": "wi", "ヱ": "we", "ヲ": "wo", "ン": "n",
    "ガ": "ga", "ギ": "gi", "グ": "gu", "ゲ": "ge", "ゴ": "go",
    "ザ": "za", "ジ": "ji", "ズ": "zu", "ゼ": "ze", "ゾ": "zo",
    "ダ": "da", "ヂ": "ji", "ヅ": "zu", "デ": "de", "ド": "do",
    "バ": "ba", "ビ": "bi", "ブ": "bu", "ベ": "be", "ボ": "bo",
    "パ": "pa", "ピ": "pi", "プ": "pu", "ペ": "pe", "ポ": "po",
    "ァ": "a", "ィ": "i", "ゥ": "u", "ェ": "e", "ォ": "o",
    "ャ": "ya", "ュ": "yu", "ョ": "yo", "ヮ": "wa",
    "ヴ": "vu",
}
_VOWEL = {"a": "a", "i": "i", "u": "u", "e": "e", "o": "o"}


def kana_to_romaji(kana):
    """Hepburn with kana-based long vowels (toukyou, gakkou), as in the
    N5 data. Sokuon doubles the next consonant (chi -> tchi)."""
    out = []
    i = 0
    while i < len(kana):
        ch = kana[i]
        if ch in "っッ":
            # peek next syllable romaji
            nxt = ""
            if i + 1 < len(kana):
                two = kana[i + 1:i + 3]
                if two in _DIGRAPH:
                    nxt = _DIGRAPH[two]
                elif kana[i + 1] in _SINGLE:
                    nxt = _SINGLE[kana[i + 1]]
            if nxt:
                if nxt.startswith("ch"):
                    out.append("t")
                elif nxt[0] not in "aiueo":
                    out.append(nxt[0])
            i += 1
            continue
        if ch == "ー":
            # repeat previous vowel
            for prev in reversed(out):
                v = "".join(c for c in prev if c in "aiueo")
                if v:
                    out.append(v[-1])
                    break
            i += 1
            continue
        two = kana[i:i + 2]
        if two in _DIGRAPH:
            out.append(_DIGRAPH[two])
            i += 2
            continue
        if ch in _SINGLE:
            r = _SINGLE[ch]
            if r == "n" and i + 1 < len(kana):
                nxt = kana[i + 1]
                if nxt in "あいうえおやゆよアイウエオヤユヨ":
                    r = "n'"
            out.append(r)
            i += 1
            continue
        out.append(ch)  # kanji or unknown: pass through (should not happen)
        i += 1
    return "".join(out)


# ---------------------------------------------------------------- sources
kd = {}
root = ET.parse(os.path.join(SRC, "kanjidic2.xml")).getroot()
for ch_el in root.findall("character"):
    lit = ch_el.findtext("literal")
    misc = ch_el.find("misc")
    on, kun, mean = [], [], []
    rm = ch_el.find("reading_meaning")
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

ORDER = sorted([c for c, d in kd.items() if d["jlpt"] == "3"],
               key=lambda c: kd[c]["freq"])
assert len(ORDER) == 181, len(ORDER)
N5SET = {c for c, d in kd.items() if d["jlpt"] == "4"}
assert not (set(ORDER) & N5SET)


def load_vocab(fn):
    out = {}
    with open(os.path.join(SRC, fn), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["word"]] = r
    return out


VOCAB = {}  # word -> (reading, romaji, gloss, level_rank) N4 < N5 < N3
for fn, rank in (("vocab-n3.csv", 2), ("vocab-n5.csv", 1), ("vocab-n4.csv", 0)):
    for w, r in load_vocab(fn).items():
        VOCAB[w] = (r["reading"], r["romaji"],
                    r["meanings"].split(";")[0].strip(), rank)

JM = []  # (written, reading, gloss) from JMdict common
_jm = json.load(open(os.path.join(SRC, "jmdict-eng-common-3.6.2.json")))
for entry in _jm["words"]:
    kanji_forms = [k["text"] for k in entry.get("kanji", []) if k.get("common", True)]
    if not kanji_forms:
        continue
    kana = [k["text"] for k in entry.get("kana", []) if k.get("common", True)]
    if not kana:
        continue
    gloss = None
    for sense in entry.get("sense", []):
        gs = [g["text"] for g in sense.get("gloss", []) if g.get("lang", "eng") == "eng"]
        if gs:
            gloss = gs[0]
            break
    if not gloss:
        continue
    for form in kanji_forms:
        JM.append((form, kana[0], gloss))
JM_BY_CHAR = {}
for form, reading, gloss in JM:
    for c in form:
        JM_BY_CHAR.setdefault(c, []).append((form, reading, gloss))

# ------------------------------------------------------------- kun curation
def kun_parts(k):
    """KANJIDIC2 kun 'あ.う' / '-あ' / 'あ' -> (display, stem, okurigana)."""
    raw = k
    if "." in raw:
        stem, oku = raw.split(".", 1)
        disp = f"{stem}({oku})"
    else:
        stem, oku = raw, ""
        disp = raw
    return disp, stem.lstrip("-"), oku


def kun_attested(ch, stem, oku):
    """Count real words (vocab CSVs + JMdict common) whose written form
    contains ch followed by the okurigana and whose reading starts with
    the stem and ends with the okurigana."""
    n = 0
    words = [w for w in VOCAB if ch in w]
    words += [f for f, _, _ in JM_BY_CHAR.get(ch, [])]
    for w in set(words):
        if ch not in w:
            continue
        suffix = w.split(ch, 1)[1]
        if oku and not suffix.startswith(oku):
            continue
        reading = None
        if w in VOCAB:
            reading = VOCAB[w][0]
        else:
            for f, r, _g in JM_BY_CHAR.get(ch, []):
                if f == w:
                    reading = r
                    break
        if reading and reading.startswith(stem) and (not oku or reading.endswith(oku) or oku in reading):
            n += 1
    return n


def curate_kun(ch, kun_list):
    scored = []
    for idx, k in enumerate(kun_list):
        disp, stem, oku = kun_parts(k)
        scored.append((kun_attested(ch, stem, oku), idx, disp))
    attested = [s for s in scored if s[0] > 0]
    attested.sort(key=lambda s: (-s[0], s[1]))
    picked = [d for _n, _i, d in attested[:5]]
    if not picked:
        picked = [kun_parts(k)[0] for k in kun_list[:2]]
    elif len(picked) < 3:
        # top up with the dictionary's first readings not already picked
        for _n, _i, d in sorted(scored, key=lambda s: s[1]):
            if len(picked) >= 3:
                break
            if d not in picked:
                picked.append(d)
    return picked


# ---------------------------------------------------------------- examples
def pick_examples(ch):
    cand = []  # (level_rank, is_self, len, gloss_len, word, reading, romaji, gloss)
    for w, (reading, romaji, gloss, rank) in VOCAB.items():
        if ch in w and len(w) <= 4 and reading and len(gloss) <= 42:
            cand.append((rank, 0 if w == ch else 1, len(w), len(gloss),
                         w, reading, romaji, gloss))
    cand.sort()
    out, seen = [], set()
    for _r, _s, _l, _g, w, reading, romaji, gloss in cand:
        if w not in seen:
            out.append((w, reading, romaji, gloss))
            seen.add(w)
        if len(out) == 2:
            return out
    # JMdict fallback
    jm = []
    for form, reading, gloss in JM_BY_CHAR.get(ch, []):
        if len(form) <= 4 and len(gloss) <= 42 and form not in seen:
            jm.append((0 if form == ch else 1, len(form), len(gloss),
                       form, reading, kana_to_romaji(reading), gloss))
    jm.sort()
    for _s, _l, _g, w, reading, romaji, gloss in jm:
        if w not in seen:
            out.append((w, reading, romaji, gloss))
            seen.add(w)
        if len(out) == 2:
            break
    return out


# ------------------------------------------------------- manual overrides
# Filled in after review of the auto-built table: beginner senses first,
# peripheral dictionary senses dropped. Every reading/meaning kept here
# is a KANJIDIC2 reading/meaning (or a substring of one).
OVERRIDES = {
    # --- meanings: beginner senses first (all KANJIDIC2 meanings) ---
    "発": dict(meanings=["departure", "publish", "emit"]),
    "京": dict(meanings=["capital"],
               examples=[("東京", "とうきょう", "toukyou", "Tokyo"),
                         ("京都", "きょうと", "kyouto", "Kyoto")]),
    "主": dict(meanings=["master", "chief", "main thing"],
               examples=[("主人", "しゅじん", "shujin", "owner; master"),
                         ("主張", "しゅちょう", "shuchou", "claim; insistence")]),
    "計": dict(meanings=["plan", "measure", "plot"]),
    "工": dict(meanings=["craft", "construction"]),
    "真": dict(meanings=["true", "reality"]),
    "便": dict(meanings=["convenience", "facility"]),
    "洗": dict(meanings=["wash"]),
    "首": dict(meanings=["neck"]),
    "働": dict(meanings=["work"]),
    "送": dict(meanings=["send"]),
    # --- ON readings: drop rare suffix/secondary readings ---
    "音": dict(on=["オン", "イン"]),
    "住": dict(on=["ジュウ"]),
    "楽": dict(on=["ガク", "ラク"]),
    "弟": dict(on=["テイ", "ダイ"]),
    "区": dict(on=["ク"]),
    # --- KUN readings: remove near-duplicates and obscure forms ---
    "事": dict(kun=["こと"]),
    "自": dict(kun=["みずか(ら)"]),
    "合": dict(kun=["あ(う)", "あ(わせる)", "-あい"]),
    "回": dict(kun=["まわ(る)", "まわ(す)", "-まわ(り)"]),
    "通": dict(kun=["とお(る)", "とお(す)", "かよ(う)", "-とお(り)"]),
    "理": dict(kun=[]),
    "県": dict(kun=[]),
    "作": dict(kun=["つく(る)"]),
    "度": dict(kun=["たび"]),
    "思": dict(kun=["おも(う)"]),
    "問": dict(kun=["と(う)", "と(い)"]),
    "開": dict(kun=["ひら(く)", "ひら(ける)", "あ(く)", "あ(ける)"]),
    "明": dict(kun=["あか(るい)", "あか(り)", "あき(らか)", "あ(く)", "あ(ける)"]),
    "切": dict(kun=["き(る)", "き(れる)", "-き(り)"]),
    "使": dict(kun=["つか(う)"]),
    "止": dict(kun=["と(まる)", "と(める)", "や(む)", "や(める)"]),
    "画": dict(kun=["えが(く)"]),
    "強": dict(kun=["つよ(い)", "つよ(まる)", "つよ(める)"]),
    "急": dict(kun=["いそ(ぐ)"],
               # v3: the bare single-kanji example 急（きゅう / urgent) is
               # not a usable word - use the verb 急ぐ instead.
               examples=[("急ぐ", "いそぐ", "isogu", "to hurry"),
                         ("急行", "きゅうこう", "kyuukou", "express train")]),
    "帰": dict(kun=["かえ(る)", "かえ(す)"]),
    "注": dict(kun=["そそ(ぐ)", "つ(ぐ)"]),
    "病": dict(kun=["やまい"]),
    "質": dict(kun=[]),
    "銀": dict(kun=[]),
    "医": dict(kun=[]),
    "字": dict(kun=[]),
    "秋": dict(kun=["あき"]),
    "姉": dict(kun=["あね"]),
    "肉": dict(kun=[]),
    "悪": dict(kun=["わる(い)"]),
    "去": dict(kun=["さ(る)"]),
    "台": dict(kun=[], meanings=["a stand", "counter for machines and vehicles"]),
    "広": dict(kun=["ひろ(い)", "ひろ(める)", "ひろ(がる)", "ひろ(げる)"]),
    "弱": dict(kun=["よわ(い)", "よわ(まる)", "よわ(める)"],
               examples=[("弱い", "よわい", "yowai", "weak"),
                         ("弱点", "じゃくてん", "jakuten", "weak point")]),
    # --- examples: clearer / more basic words and glosses ---
    "私": dict(examples=[("私", "わたし", "watashi", "I; me"),
                         ("私達", "わたしたち", "watashitachi", "we; us")]),
    "心": dict(examples=[("心", "こころ", "kokoro", "heart; mind"),
                         ("安心", "あんしん", "anshin", "relief; peace of mind")]),
    "世": dict(examples=[("世界", "せかい", "sekai", "the world"),
                         ("世話", "せわ", "sewa", "care; looking after")]),
    "元": dict(examples=[("元気", "げんき", "genki", "healthy; energetic"),
                         ("元", "もと", "moto", "origin; former")]),
    "知": dict(examples=[("知る", "しる", "shiru", "to know"),
                         ("知らせる", "しらせる", "shiraseru", "to tell; to notify")]),
    "究": dict(examples=[("研究", "けんきゅう", "kenkyuu", "research"),
                         ("研究者", "けんきゅうしゃ", "kenkyuusha", "researcher")]),
    "漢": dict(examples=[("漢字", "かんじ", "kanji", "Chinese characters"),
                         ("漢語", "かんご", "kango", "Chinese-derived words")]),
    "暗": dict(examples=[("暗い", "くらい", "kurai", "dark"),
                         ("暗記", "あんき", "anki", "memorization")]),
    "低": dict(examples=[("低い", "ひくい", "hikui", "low"),
                         ("最低", "さいてい", "saitei", "lowest; worst")]),
    "家": dict(examples=[("家", "いえ", "ie", "house; home"),
                         ("家族", "かぞく", "kazoku", "family")]),
    "引": dict(examples=[("引く", "ひく", "hiku", "to pull"),
                         ("引き出し", "ひきだし", "hikidashi", "drawer")]),
    "声": dict(examples=[("声", "こえ", "koe", "voice"),
                         ("大声", "おおごえ", "oogoe", "loud voice")]),
    "英": dict(examples=[("英語", "えいご", "eigo", "English language"),
                         ("英会話", "えいかいわ", "eikaiwa", "English conversation")]),
    "赤": dict(examples=[("赤", "あか", "aka", "red"),
                         ("赤い", "あかい", "akai", "red")]),
    "色": dict(examples=[("色", "いろ", "iro", "colour"),
                         ("景色", "けしき", "keshiki", "scenery; view")]),
    # --- v2 external-review fixes (ChatGPT + Claude, 2026-11-22) ---
    # KUN order: the basic standalone reading first, compound forms last.
    "持": dict(kun=["も(つ)", "も(てる)", "-も(ち)"]),
    "待": dict(kun=["ま(つ)", "-ま(ち)"]),
    "乗": dict(kun=["の(る)", "の(せる)", "-の(り)"]),
    # Examples: no bare single-kanji / prefix-like / over-hard words.
    "不": dict(examples=[("不便", "ふべん", "fuben", "inconvenience"),
                         ("不安", "ふあん", "fuan", "anxiety; uneasiness")]),
    "用": dict(examples=[("用事", "ようじ", "youji", "errand; business"),
                         ("利用", "りよう", "riyou", "utilization")]),
    "正": dict(examples=[("正しい", "ただしい", "tadashii", "correct"),
                         ("正解", "せいかい", "seikai", "correct answer")]),
    "軽": dict(meanings=["lightly", "unimportant"],
               examples=[("軽い", "かるい", "karui", "light"),
                         ("手軽", "てがる", "tegaru", "easy; simple")]),
    "早": dict(examples=[("早い", "はやい", "hayai", "early"),
                         ("早朝", "そうちょう", "souchou", "early morning")]),
    "門": dict(kun=["かど"],
               examples=[("門", "もん", "mon", "gate"),
                         ("校門", "こうもん", "koumon", "school gate")]),
    "重": dict(examples=[("重い", "おもい", "omoi", "heavy"),
                         ("体重", "たいじゅう", "taijuu", "body weight")]),
    "有": dict(examples=[("有名", "ゆうめい", "yuumei", "famous"),
                         ("有料", "ゆうりょう", "yuuryou", "paid; not free")]),
    "暑": dict(examples=[("暑い", "あつい", "atsui", "hot"),
                         ("暑さ", "あつさ", "atsusa", "heat")]),
    "寒": dict(examples=[("寒い", "さむい", "samui", "cold"),
                         ("寒さ", "さむさ", "samusa", "cold")]),
    "都": dict(examples=[("東京都", "とうきょうと", "toukyouto", "Tokyo Metropolis"),
                         ("都合", "つごう", "tsugou", "circumstances")]),
    "味": dict(examples=[("味", "あじ", "aji", "flavour"),
                         ("味方", "みかた", "mikata", "ally; supporter")]),
    # Okurigana: modern forms 終わる / 起こす (not 終る / 起す).
    "終": dict(kun=["お(わる)", "お(える)"],
               examples=[("終わり", "おわり", "owari", "the end"),
                         ("終わる", "おわる", "owaru", "to finish")]),
    "起": dict(kun=["お(きる)", "お(こる)", "お(こす)"],
               examples=[("起こす", "おこす", "okosu", "to wake"),
                         ("起きる", "おきる", "okiru", "to get up")]),
    # --- v3 external-review fixes (ChatGPT + Claude re-check, 2026-11-22) ---
    # 冬期 is stiff for N4 learners; 冬休み is the everyday word.
    "冬": dict(examples=[("冬", "ふゆ", "fuyu", "winter"),
                         ("冬休み", "ふゆやすみ", "fuyuyasumi", "winter vacation")]),
}

# v2 external-review gloss fixes, keyed by example word and applied to
# every kanji that uses the word (e.g. 計画 under both 画 and 計).
EXAMPLE_GLOSS_FIX = {
    "運動": "exercise; physical activity",
    "入院": "hospitalization",
    "生産": "production",
    "計画": "plan",
    "急行": "express train",
    "招待": "invitation",
    "経験": "experience",
    "勉強": "study; studying",
    "同一": "identical; the same",
    "漫画": "manga; comics",
    "便利": "convenient",
    "最近": "recently; these days",
    "夜": "night",
    "今度": "this time; next time",
    "太い": "thick",
    "研究室": "laboratory",
    "兄弟": "siblings; brothers and sisters",
    # sibling entries: drop the JMdict register tags, unify the style
    "兄": "older brother",
    "姉": "older sister",
    "妹": "younger sister",
    "お姉さん": "older sister (polite)",
    "好き": "to like; fond of",
    "大好き": "to really like; to love",
    "親切": "kind",
    "昼休み": "lunch break",
    "悪口": "bad-mouthing",
    "開く": "to open",
    # v3 re-check: noun glosses for noun words （退院・運転）, and the
    # singular dictionary form for 農民.
    "退院": "hospital discharge",
    "運転": "driving",
    "農民": "farmer",
}

KANJI = []
problems = []
for ch in ORDER:
    d = kd[ch]
    ov = OVERRIDES.get(ch, {})
    on = ov.get("on", d["on"][:3])
    kun = ov.get("kun", curate_kun(ch, d["kun"]))
    meanings = ov.get("meanings", d["meanings"][:3])
    ex = ov.get("examples", pick_examples(ch))
    ex = [(w, r, rom, EXAMPLE_GLOSS_FIX.get(w, g)) for w, r, rom, g in ex]
    if len(ex) < 2:
        problems.append(f"{ch}: only {len(ex)} example(s): {ex}")
    for w, *_ in ex:
        if ch not in w:
            problems.append(f"{ch}: example {w} does not contain the kanji")
    KANJI.append({"char": ch, "on": on, "kun": kun, "meanings": meanings,
                  "strokes": d["strokes"], "examples": ex})

with open(os.path.join(BASE, "kanji_data_n4.py"), "w", encoding="utf-8") as f:
    f.write('"""Generated by build_kanji_data_n4.py - do not edit by hand.\n')
    f.write("Data: KANJIDIC2 old-Level-3 list (181 kanji, EDRDG, CC BY-SA 4.0),\n")
    f.write("OpenJLPT vocabulary (CC BY-SA 4.0) and JMdict (EDRDG) examples.\n")
    f.write('"""\n')
    f.write("KANJI = ")
    f.write(repr(KANJI))
    f.write("\n")

print(f"kanji: {len(KANJI)}")
print(f"problems: {len(problems)}")
for p in problems:
    print(" -", p)
for k in KANJI:
    print(k["char"], "| ON:", ",".join(k["on"]), "| KUN:", ",".join(k["kun"]),
          "| M:", "; ".join(k["meanings"]), "| S:", k["strokes"],
          "| EX:", " / ".join(f"{w}({r}/{g})" for w, r, _rom, g in k["examples"]))

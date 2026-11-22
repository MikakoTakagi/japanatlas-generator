# -*- coding: utf-8 -*-
"""Stage 2 builder for Product 3 v4.2: JLPT N5 Vocabulary Workbook.

v4.2 changes (credit wording + minor unification, from the Claude
final confirmation of v4.1): ワイシャツ gloss unified to "dress shirt"
(it was "business shirt", while its example translation already said
"dress shirt"). Word list, examples, readings and notes unchanged.

v4.1 changes (from the Claude final check of v4): 一月 example drops the
duration form 一月間 (彼は一月ここにいます。 / reading ひとつき, not
ひとつきかん), and the ページ example reading writes the counter with
its gemination (ひゃっ ぺーじ, not ひゃっページ). Word list unchanged.

v4 changes (final pass after the Claude conditional pass of v3):
notes for 一月 (ichigatsu vs hitotsuki) and 何 (なん/なに readings),
example fixes for 呼ぶ (invite, not call), 頭 and 鼻 (the translation
must name the headword meaning: head / nose). Word list unchanged:
おじさん was confirmed ABSENT from the OpenJLPT source list
(sources/vocab-n5.csv, 674 rows), so it is not added.

v3 changes (from the ChatGPT/Claude re-check of v2): example-reading tense
agreement, context readings (国=くに in return-home sentences), numeral+
counter reading table fixes (くじ/さんがい/ひゃっページ/なにを/なにか/
にほん/このはこ), katakana words keep katakana in reading lines, gloss
fixes (こそあど remaining items, meal expressions, 狭い), and three
example sentences replaced （一月/。年/家庭）.
Changes vs v1 (driven by the ChatGPT/Claude external review of v1):
- Example sentences: ALL 674 newly written for this book (examples_v2_*.py);
  no Tatoeba/OpenJLPT sentences. Simple N5 patterns, 1:1 EN translation.
- Example readings: SudachiPy token readings converted to ORTHOGRAPHIC kana
  (particles は・へ・を keep their written kana, never わ・え), then fixed
  with READING_OVERRIDES_V2 after a full manual review pass.
- Glosses: v1 adjudicated fixes + v2 curation (dictionary-tag removal,
  kosoado distinctions, US English throughout, POS label unification).
Emits vocab_data_v42.json for make_vocab_workbook_v42.py.
"""
import json, sys
sys.path.insert(0, ".")
from sudachipy import Dictionary, SplitMode

import examples_v2_1, examples_v2_2, examples_v2_3, examples_v2_4

EXAMPLES = {}
for mod in (examples_v2_1, examples_v2_2, examples_v2_3, examples_v2_4):
    for k, v in mod.EXAMPLES.items():
        assert k not in EXAMPLES, f"duplicate example key: {k}"
        EXAMPLES[k] = v

# v3 example replacements (v2 re-check): translation alignment + sentences
# whose headword reading cannot be misread another way.
EXAMPLE_OVERRIDES_V3 = {
    "遅い": ("バスは遅いです。", "The bus is slow."),
    "一緒": ("一緒に行きます。", "I'll go with you."),
    "一月": ("彼は一月間ここにいます。", "He will be here for one month."),
    "年": ("今年はいい年です。", "This year is a good year."),
    "家庭": ("私の家庭はにぎやかです。", "My household is lively."),
}
EXAMPLES.update(EXAMPLE_OVERRIDES_V3)

# v4 example replacements (final pass): 呼ぶ must not share かける's
# "call" translation; 頭/鼻 translations must name the headword meaning.
EXAMPLE_OVERRIDES_V4 = {
    "呼ぶ": ("友達を呼びます。", "I'll invite my friend over."),
    "頭": ("彼の頭は大きいです。", "His head is big."),  # 頭が痛いです。 is 痛い's own example
    "鼻": ("鼻が痛いです。", "My nose hurts."),
}
EXAMPLES.update(EXAMPLE_OVERRIDES_V4)

# v4.1 example replacement (Claude final check of v4): 一月間ここにいます
# reads unnaturally; the plain 一月 form keeps the one-month meaning with
# the headword reading ひとつき. English keeps the v3/v4 sense.
EXAMPLE_OVERRIDES_V41 = {
    "一月": ("彼は一月ここにいます。", "He will be here for one month."),
}
EXAMPLES.update(EXAMPLE_OVERRIDES_V41)

stage1 = json.load(open("vocab_stage1.json", encoding="utf-8"))
by_word = {w["word"]: w for w in stage1}
assert len(by_word) == len(stage1) == 674

# ---------------------------------------------------------------- gloss fixes
# v1 adjudicated fixes (kept) + v2 curation. Values replace meanings entirely.
GLOSS_FIX = {
    # --- v1 fixes (verified against JMdict in the v1 pass) ---
    "遊ぶ": ["to play", "to enjoy oneself"],
    "いただきます": ["thank you for the meal"],
    "お酒": ["alcohol", "sake"],
    "お弁当": ["bento", "Japanese box lunch"],
    "おまわりさん": ["police officer"],
    "ごめんなさい": ["I'm sorry", "excuse me"],
    "はじめまして": ["nice to meet you"],
    "文章": ["sentence", "writing"],
    "町": ["town"],
    "私": ["I", "me"],
    "どちら": ["which (of two)"],
    "かける": ["to make (a phone call)"],
    "差す": ["to hold up (an umbrella)"],
    "乗る": ["to get on", "to board"],
    "開く": ["to open", "to be open"],
    "曇る": ["to get cloudy"],
    "困る": ["to be troubled"],
    "分かる": ["to understand"],
    # --- v2: dictionary-tag removal / register-note unification ---
    "こんにちは": ["hello", "good day"],
    "おはよう": ["good morning"],
    "兄": ["older brother"],
    "姉": ["older sister"],
    "妹": ["younger sister"],
    "兄弟": ["siblings"],
    "お母さん": ["mother"],
    "お父さん": ["father"],
    "お兄さん": ["older brother"],
    "お姉さん": ["older sister"],
    "奥さん": ["wife"],
    "お祖父さん": ["grandfather", "elderly man"],
    "おばあさん": ["grandmother", "elderly woman"],
    "ある": ["to be", "to exist"],
    "いる": ["to be", "to exist"],
    "古い": ["old"],
    "降る": ["to fall (rain, snow)"],
    "鳴く": ["to make a sound (of an animal)"],
    "より": ["than"],
    "着る": ["to wear", "to put on"],
    # --- v2: mandated corrections from the external review ---
    "かばん": ["bag"],
    "少ない": ["few", "little (not many)"],
    "少し": ["a little", "a bit"],
    "ちょっと": ["a little", "just a moment"],
    "中": ["inside", "in"],
    "太い": ["thick"],
    "暗い": ["dark", "gloomy"],
    "涼しい": ["cool"],
    "まずい": ["bad-tasting", "bad (uh-oh)"],
    "温い": ["lukewarm"],
    "あちら": ["over there", "that way"],
    "そちら": ["there (near you)", "that way"],
    "そっち": ["there (near you)", "that way (casual)"],
    "あっち": ["over there (casual)"],
    "向こう": ["over there", "the other side"],
    "こちら": ["this way", "this person"],
    "こっち": ["this way (casual)"],
    "一日": ["one day"],
    "二十歳": ["twenty years old"],
    # --- v3: mandated corrections from the v2 re-check ---
    "いただきます": ["(expression said before eating) thank you for the meal"],
    "ごちそうさま": ["(expression said after eating) thank you for the meal"],
    "あれ": ["that over there"],
    "それ": ["that (near you)"],
    "その": ["that (near you)"],
    "どっち": ["which (of two)", "which way"],
    "どの": ["which"],
    "狭い": ["narrow; small, cramped"],
    # --- v2: US English + beginner curation ---
    "色": ["color"],
    "キロ": ["kilometer", "kilogram"],
    "メートル": ["meter"],
    "飛行機": ["airplane"],
    "映画館": ["movie theater"],
    "セーター": ["sweater"],
    "ズボン": ["pants"],
    "左": ["left side"],
    "夏休み": ["summer vacation"],
    "休み": ["rest", "a day off"],
    "戸": ["Japanese-style door"],
    "ドア": ["Western-style door"],
    "ボールペン": ["ballpoint pen"],
    "コート": ["coat"],
    "地下鉄": ["subway"],
    "電車": ["train"],
    "自動車": ["car", "automobile"],
    "警官": ["police officer"],
    "医者": ["doctor"],
    "鶏肉": ["chicken"],
    "昼御飯": ["lunch"],
    "晩御飯": ["dinner"],
    "八百屋": ["vegetable shop"],
    "ポスト": ["mailbox"],
    "隣": ["next door", "next to"],
    "下手": ["not good at", "poor (at)"],
    "強い": ["strong"],
    "結構": ["enough", "all right"],
    "りっぱ": ["splendid", "impressive"],
    "賑やか": ["lively", "bustling"],
    "じゃ": ["well then (casual)"],
    "では": ["well then", "in that case"],
    "それでは": ["if that is the case", "well then"],
    "どなた": ["who (polite)"],
    "方": ["person (polite)"],
    "大勢": ["many people"],
    "留学生": ["international student"],
    "勤める": ["to work for"],
    "かかる": ["to take (time or money)"],
    "消す": ["to turn off", "to erase"],
    "押す": ["to push", "to press"],
    "帰る": ["to go home", "to return"],
    "出す": ["to take out", "to put out"],
    "吸う": ["to smoke", "to breathe in"],
    "止まる": ["to stop"],
    "取る": ["to take"],
    "撮る": ["to take (a photo)"],
    "無くす": ["to lose"],
    "並ぶ": ["to line up"],
    "並べる": ["to line up (things)", "to arrange"],
    "飛ぶ": ["to fly"],
    "磨く": ["to brush (teeth)", "to polish"],
    "呼ぶ": ["to call", "to invite"],
    "頼む": ["to ask (a favor)", "to request"],
    "返す": ["to return (something)"],
    "やる": ["to do (casual)"],
    "脱ぐ": ["to take off (clothes)"],
    "はく": ["to wear (lower body)"],
    "口": ["mouth"],
    "背": ["back", "height"],
    "後": ["after"],
    "前": ["front", "before"],
    "夜": ["night"],
    "昼": ["midday", "noon"],
    "角": ["corner"],
    "花瓶": ["vase"],
    "コップ": ["glass"],
    "飲み物": ["drink"],
    "風邪": ["cold"],
    "廊下": ["hallway"],
    "食堂": ["cafeteria", "dining hall"],
    "喫茶店": ["coffee shop"],
    "たばこ": ["cigarettes", "tobacco"],
    "電気": ["electric light", "electricity"],
    "玄関": ["entryway", "entrance hall"],
    "料理": ["cooking", "cuisine"],
    "掃除": ["cleaning"],
    "勉強": ["study"],
    "練習": ["practice"],
    "散歩": ["a walk", "a stroll"],
    "授業": ["lesson", "class"],
    "切手": ["stamp"],
    "ノート": ["notebook"],
    "本棚": ["bookshelf"],
    "スポーツ": ["sports"],
    "写真": ["photo", "photograph"],
    "楽しい": ["fun", "enjoyable"],
    "おもしろい": ["interesting", "funny"],
    "どう": ["how"],
    "どうして": ["why"],
    "いかが": ["how (polite)"],
    "など": ["and so on", "etc."],
    "聞く": ["to listen to", "to ask"],
    "午前": ["morning", "a.m."],
    "午後": ["afternoon", "p.m."],
    "二日": ["the second day", "two days"],
    "三日": ["the third day", "three days"],
    "四日": ["the fourth day", "four days"],
    "五日": ["the fifth day", "five days"],
    "六日": ["the sixth day", "six days"],
    "七日": ["the seventh day", "seven days"],
    "八日": ["the eighth day", "eight days"],
    "九日": ["the ninth day", "nine days"],
    "十日": ["the tenth day", "ten days"],
    "二十日": ["the twentieth day", "twenty days"],
    "英語": ["English"],
    "あびる": ["to bathe", "to take a shower"],
    # --- v4.2: gloss unified with the example translation ---
    "ワイシャツ": ["dress shirt"],
}

# notes rendered after the meanings on the entry line (not part of quizzes)
NOTES = {
    "一日": "(the 1st day of the month is read ついたち, tsuitachi)",
    "一月": "(usually read いちがつ, ichigatsu, and means January; read ひとつき, it means one month)",
    "何": "(two readings: なん, nan, and なに, nani)",
    "七日": "(a period of seven days is usually 七日間, nanokakan)",
    "どの": "(always used before a noun, e.g. どの本 = which book)",
}

POS_FIX = {
    "コピーする": "verb",
    "半分": "noun",
    "男の子": "noun",
    "女の子": "noun",
    "毎朝": "noun", "毎月": "noun", "毎週": "noun",
    "毎日": "noun", "毎年": "noun", "毎晩": "noun",
}

# US-English safety net applied to any gloss not explicitly fixed above
US_MAP = [
    ("colour", "color"), ("kilometre", "kilometer"), ("metre", "meter"),
    ("aeroplane", "airplane"), ("favour", "favor"), ("organised", "organized"),
    ("centre", "center"), ("jumper", "jumper"), ("trousers", "pants"),
    ("cinema", "movie theater"), ("luke warm", "lukewarm"),
    ("senior-citizen", "senior citizen"), ("senior citizen", "elderly person"),
]

for word, glosses in GLOSS_FIX.items():
    assert word in by_word, f"GLOSS_FIX key not in data: {word}"
    by_word[word]["meanings"] = glosses
for w in stage1:
    if w["word"] not in GLOSS_FIX:
        out = []
        for g in w["meanings"]:
            for uk, us in US_MAP:
                g = g.replace(uk, us)
            out.append(g)
        w["meanings"] = out
    if w["word"] in POS_FIX:
        w["pos"] = POS_FIX[w["word"]]
    # 'word' fallback labels -> specific labels (conj / adj-f sources)
    if w["pos"] == "word":
        w["pos"] = "conjunction" if w["pos_raw"].startswith("conj") else "pre-noun word"
    w["note"] = NOTES.get(w["word"], "")
    # split any gloss element that still hides two senses behind ';'
    fixed = []
    for g in w["meanings"]:
        fixed += [p.strip() for p in g.split(";")]
    w["meanings"] = [g for g in fixed if g]
    assert 1 <= len(w["meanings"]) <= 3, (w["word"], w["meanings"])

# tag scan: no JMdict register/usage tags may survive in any gloss
import re
TAG_RE = re.compile(r"\(([^)]*)\)")
BAD_TAGS = {"id", "abbreviation", "humble", "honorific", "honorable",
            "colloquial", "vulgar", "archaic", "obsolete",
            "e.g. rain or snow", "used for comparison", "used for inanimate objects",
            "used for people and animals", "not used for people",
            "from the shoulders down", "daytime greeting, id"}
for w in stage1:
    for g in w["meanings"]:
        for m in TAG_RE.findall(g):
            assert m.strip().lower() not in BAD_TAGS, (w["word"], g)
        assert "  " not in g

# ---------------------------------------------------------------- examples
assert set(EXAMPLES) == set(by_word), (
    f"example coverage mismatch: missing={sorted(set(by_word) - set(EXAMPLES))[:10]} "
    f"extra={sorted(set(EXAMPLES) - set(by_word))[:10]}")
for word, (ja, en) in EXAMPLES.items():
    w = by_word[word]
    w["example_ja"], w["example_en"] = ja, en
    w["example_src"] = "v41-original"

# ---------------------------------------------------------------- readings
tok = Dictionary().create()

def kata2hira(s):
    return "".join(chr(ord(c) - 0x60) if 0x30A1 <= ord(c) <= 0x30F6 else c for c in s)

def sudachi_reading(sentence):
    """Orthographic-kana reading: dictionary readings per token, but the
    particles は・へ・を keep their WRITTEN kana (never わ・え・を->ヲ)."""
    parts = []
    for m in tok.tokenize(sentence, SplitMode.C):
        surf = m.surface()
        if surf in ("は", "へ", "を") and m.part_of_speech()[0] == "助詞":
            parts.append(surf)
        elif any("ァ" <= ch <= "ン" or ch == "ー" for ch in surf) and not any(
                "一" <= ch <= "鿿" for ch in surf):
            # katakana word: keep the reading in katakana, as written
            parts.append(m.reading_form())
        else:
            parts.append(kata2hira(m.reading_form()))
    s = " ".join(parts)
    for p in "。、？！":
        s = s.replace(" " + p, p)
    return s

# Filled after the full manual review of generated readings (see
# readings_review_v3.txt). Keyed by headword. 62 entries: Sudachi chose a
# wrong sense/reading (ひらき for 開く, つらい for spicy 辛い, けいにく for
# 鶏肉, なんどき for 何時, じゅうぶん for 三十分, にとうか for 二十日,
# いちがつ for 一月=ひとつき, まいつき/まいとし vs headwords, あす vs
# headword あした, ななじ vs しちじ, よんか/よんつ vs よっか/よっつ,
# ようつ vs やっつ, むいつ vs むっつ, さんひゃく vs さんびゃく,
# よんにん vs よにん, ぬくい vs ぬるい, さくや vs ゆうべ, もと vs した)
# or split a lexical reading into pieces (〜つ counters, days of month).
READING_OVERRIDES_V2 = {
    "開く": "ドア が あき まし た。",
    "明日": "あした テスト が あり ます。",
    "一日": "いちにち かかり ます。",
    "五日": "いつか に ともだち に あい ます。",
    "五つ": "りんご が いつつ あり ます。",
    "今": "いま なんじ です か。",
    "起きる": "しち じ に おき ます。",
    "お祖父さん": "おじいさん は はちじゅっさい です。",
    "一昨日": "おととい えいが を み まし た。",
    "一昨年": "おととし にっぽん に き まし た。",
    "おばあさん": "おばあさん は ななじゅっさい です。",
    "買い物": "あした かいもの に いき ます。",
    "家族": "わたし の かぞく は よにん です。",
    "辛い": "この カレー は からい です。",
    "カレー": "カレー は からい です。",
    "カップ": "カップ を ふたつ ください。",
    "かかる": "ここ から がっこう まで さんじゅっぷん かかり ます。",
    "木": "き の した で やすみ ます。",
    "曇り": "あした は くもり です。",
    "九日": "ここのか に ひこうき で いき ます。",
    "九つ": "りんご が ここのつ あり ます。",
    "四": "しがつ に さくら が さき ます。",
    "七": "しちがつ は あつい です。",
    "生徒": "この がっこう の せいと は さんびゃくにん です。",
    "する": "あした テニス を し ます。",
    "それでは": "それでは、 また あした。",
    "たぶん": "たぶん あした は あめ です。",
    "出かける": "あした でかけ ます。",
    "十日": "とおか に かいぎ が あり ます。",
    "七日": "なのか に ともだち と あい ます。",
    "七つ": "みかん を ななつ かい まし た。",
    "卵": "たまご を ふたつ かい まし た。",
    "鶏肉": "とりにく が すき です。",
    "でも": "あめ です。 でも、 いき ます。",
    "どうして": "どうして おくれ まし た か。",
    "では": "では、 はじめ ましょう。",
    "温い": "お ちゃ が ぬるい です。",
    "パーティー": "あした パーティー が あり ます。",
    "始まる": "えいが は しち じ に はじまり ます。",
    "二十日": "はつか まで やすみ です。",
    "晩御飯": "ばんごはん は しち じ です。",
    "一月": "かれ は ひとつき ここ に い ます。",
    "二日": "ふつか に テスト が あり ます。",
    "晴れる": "あした は はれる でしょう。",
    "一つ": "りんご を ひとつ ください。",
    "二つ": "みかん を ふたつ かい まし た。",
    "毎月": "まいげつ ほん を かい ます。",
    "毎年": "まいねん くに へ かえり ます。",
    "また": "また あした。",
    "店": "あの みせ は しち じ に しまり ます。",
    "三日": "みっか に くに へ かえり ます。",
    "三つ": "たまご を みっつ かい まし た。",
    "六日": "むいか は にちようび です。",
    "六つ": "みかん が むっつ あり ます。",
    "休み": "あした は やすみ です。",
    "休む": "あした やすみ ます。",
    "八つ": "りんご を やっつ かい まし た。",
    "昨夜": "ゆうべ あめ が ふり まし た。",
    "八日": "ようか に パーティー が あり ます。",
    "四日": "よっか に ともだち が き ます。",
    "四つ": "ケーキ を よっつ かい まし た。",
    "ゆっくりと": "ゆっくりと はなし て ください。",
    "箱": "はこ に ほん を いれ まし た。",
}

# v3 reading overrides: tense agreement （毎年/三日/四日 — non-past sentences
# whose Sudachi reading came out past), context reading 国=くに (先月),
# numeral+counter table fixes (くじ/さんがい/ひゃっページ/なにを/なにか/
# にほん統一/このはこ), and readings for the three replaced sentences.
READING_OVERRIDES_V3 = {
    "先月": "せんげつ くに へ かえり まし た。",
    "九": "くじ に はじまり ます。",
    "銀行": "ぎんこう は くじ から です。",
    "授業": "じゅぎょう は くじ から です。",
    "エレベーター": "エレベーター で さんがい へ いき ます。",
    "ページ": "この ほん は ひゃっページ です。",
    "たて": "この はこ の たて は さんじゅう センチ です。",
    "何": "なに を し て い ます か。",
    "ほか": "ほか に なにか あり ます か。",
    "いつ": "いつ にほん に き まし た か。",
    "一昨年": "おととし にほん に き まし た。",
    "食べ物": "にほん の たべもの が すき です。",
    "初めて": "はじめて にほん に き まし た。",
    "飛行機": "ひこうき で にほん へ き まし た。",
    "来年": "らいねん にほん へ いき ます。",
    "一月": "かれ は ひとつきかん ここ に い ます。",
    "年": "ことし は いい とし です。",
    "家庭": "わたし の かてい は にぎやか です。",
}
READING_OVERRIDES = dict(READING_OVERRIDES_V2)
READING_OVERRIDES.update(READING_OVERRIDES_V3)
# v4: readings for the two replaced example sentences （頭/鼻）
READING_OVERRIDES.update({
    "頭": "かれ の あたま は おおきい です。",
    "鼻": "はな が いたい です。",
})
# v4.1: 一月 reverts to the plain ひとつき reading for the replaced
# sentence (the v3 override's ひとつきかん belonged to the old 一月間
# sentence); ページ writes the page counter with its gemination as its
# own token (ひゃっ ぺーじ), matching the A3 counter table.
READING_OVERRIDES.update({
    "一月": "かれ は ひとつき ここ に い ます。",
    "ページ": "この ほん は ひゃっ ぺーじ です。",
})

for w in stage1:
    if w["word"] in READING_OVERRIDES:
        w["example_reading"] = READING_OVERRIDES[w["word"]]
    else:
        w["example_reading"] = sudachi_reading(w["example_ja"])
    w["example_reading"] = w["example_reading"].replace("わたくし", "わたし")

# ---------------------------------------------------------------- units
# themed units: identical to v1
UNITS = [
    ("Greetings & Everyday Expressions", ["ありがとう","いいえ","いただきます","ええ","お願いします","おはよう","こんにちは","こんばんは","ごちそうさま","ごめんなさい","さようなら","すみません","はい","はじめまして","どうぞ","どうぞよろしく","どうも","大丈夫","じゃ","では","さあ","ください"]),
    ("People & Family", ["あなた","兄","姉","妹","お母さん","奥さん","お祖父さん","弟","男","男の子","大人","お兄さん","お姉さん","おばあさん","伯母さん","お父さん","女","女の子","外国人","家族","子供","人","一人","二人","大勢","皆さん","私","誰","どなた","友達","両親","方","医者","警官","おまわりさん","生徒","先生","学生","留学生","みんな","兄弟","自分","名前"]),
    ("Numbers & Counting", ["一","二","三","四","五","六","七","八","九","十","百","千","万","ゼロ","零","一つ","二つ","三つ","四つ","五つ","六つ","七つ","八つ","九つ","半","半分","いくつ","いくら","グラム","キロ","メートル","番号","二十歳"]),
    ("Time & Calendar", ["朝","あさって","明日","昨日","今日","今","一昨日","一昨年","去年","今年","来年","再来年","先月","今月","来月","先週","今週","来週","毎朝","毎月","毎週","毎日","毎年","毎晩","午前","午後","時間","いつ","月曜日","火曜日","水曜日","木曜日","金曜日","土曜日","日曜日","一日","二日","三日","四日","五日","六日","七日","八日","九日","十日","二十日","一月","年","晩","今晩","夜","昨夜","夕方","昼","今朝","先","後","前","次","初め","初めて","誕生日"]),
    ("Food & Drink", ["朝ごはん","昼御飯","晩御飯","夕飯","飴","お菓子","お酒","お皿","お茶","お弁当","御飯","食べ物","卵","牛肉","牛乳","果物","カレー","紅茶","コーヒー","魚","砂糖","塩","しょうゆ","肉","鶏肉","豚肉","野菜","パン","バター","水","飲み物","スプーン","フォーク","ナイフ","はし","ちゃわん","コップ","カップ","食堂","レストラン","喫茶店","料理"]),
    ("Body & Health", ["足","頭","体","口","目","耳","鼻","手","背","おなか","歯","声","病気","病院","薬","風邪","痛い","元気","丈夫","疲れる"]),
    ("Home & Daily Life", ["家","アパート","いす","入口","出口","部屋","台所","お風呂","ふろ","お手洗い","トイレ","玄関","門","庭","テーブル","ベッド","本棚","冷蔵庫","ストーブ","電気","窓","戸","ドア","廊下","階段","エレベーター","かぎ","花瓶","箱","時計","テレビ","ラジオ","ラジカセ","レコード","フィルム","テープ","テープレコーダー","せっけん","シャワー","洗濯","掃除","家庭","カレンダー","たばこ","灰皿","マッチ","物","電話"]),
    ("School & Study", ["学校","意味","英語","鉛筆","教える","覚える","言葉","作文","辞書","字引","質問","授業","宿題","教室","漢字","勉強","テスト","問題","ノート","ページ","本","ペン","ボールペン","万年筆","紙","手紙","葉書","封筒","切手","新聞","雑誌","文章","習う","練習","クラス","大学","図書館","上手","下手","机","話","ニュース"]),
    ("Work & Town", ["会社","仕事","勤める","働く","銀行","大使館","交番","交差点","公園","町","村","所","店","八百屋","デパート","ホテル","郵便局","映画館","辺","隣","建物","外国","国","ポスト"]),
    ("Travel & Transport", ["駅","自転車","自動車","車","地下鉄","電車","バス","タクシー","飛行機","旅行","荷物","地図","北","西","東","南","左","右","まっすぐ","向こう","角","橋","道","切符","乗る","降りる","着く","出かける","渡る","曲がる"]),
    ("Nature, Weather & Seasons", ["秋","雨","海","川","木","空","風","池","山","花","鳥","猫","犬","動物","ペット","天気","曇り","曇る","晴れ","晴れる","吹く","降る","咲く","鳴く","春","夏","冬","雪"]),
    ("Colors, Sizes & Shapes", ["青","青い","赤","赤い","色","黄色","黄色い","茶色","黒","黒い","白","白い","緑","大きい","大きな","小さい","小さな","長い","短い","高い","低い","広い","狭い","厚い","薄い","太い","細い","重い","軽い","丸い","たて"]),
    ("Clothes & Shopping", ["上着","シャツ","スカート","ズボン","セーター","背広","ワイシャツ","コート","服","洋服","靴","靴下","スリッパ","帽子","ネクタイ","眼鏡","ボタン","ハンカチ","かばん","財布","お金","買い物","傘","ポケット","安い","着る","脱ぐ","はく","買う","売る","貸す","借りる"]),
    ("Free Time & Fun", ["遊ぶ","映画","音楽","歌","歌う","ギター","弾く","スポーツ","泳ぐ","撮る","写真","カメラ","パーティー","散歩","休み","夏休み","走る","登る","楽しい","絵","プール","暇"]),
    ("Verbs I — Daily Actions", ["会う","開く","開ける","上げる","洗う","ある","歩く","言う","行く","入れる","起きる","置く","押す","終わる","来る","帰る","書く","する","座る","知る","住む","出す","立つ","食べる","飲む","見る","読む","聞く","話す","寝る","入る","出る","分かる","忘れる","持つ","待つ","使う","作る"]),
    ("Verbs II — More Actions", ["あびる","生まれる","かかる","かける","コピーする","困る","差す","死ぬ","閉まる","締める","閉める","消す","消える","結婚","答える","吸う","つける","できる","止まる","取る","無くす","並ぶ","並べる","なる","貼る","引く","飛ぶ","始まる","磨く","見せる","呼ぶ","渡す","切る","頼む","返す","やる","要る","いる","違う","休む"]),
    ("Adjectives I — Feelings, Tastes & Senses", ["明るい","新しい","古い","暑い","熱い","危ない","甘い","忙しい","おいしい","多い","遅い","おもしろい","辛い","かわいい","汚い","暗い","寒い","涼しい","冷たい","温い","暖かい","つまらない","まずい","悪い","若い","弱い","強い","速い","早い","遠い","近い","難しい","易しい","欲しい","いい","煩い","少ない"]),
    ("Adjectives II — Describing People & Things", ["静か","きれい","賑やか","便利","有名","大好き","好き","嫌い","りっぱ","たいへん","結構","大切","いろいろ","嫌","同じ"]),
    ("Pointing & Asking Words", ["あそこ","あちら","あっち","あの","あれ","ここ","こちら","こっち","この","これ","そこ","そちら","そっち","その","それ","どこ","どちら","どっち","どの","どれ","何","なぜ","どう","どうして","いかが","こんな"]),
    ("Adverbs, Connectors & Position Words", ["あまり","いちばん","いつも","一緒","しかし","そうして","それから","それでは","でも","たぶん","だんだん","ちょうど","ちょっと","すぐ","すぐに","少し","たくさん","とても","また","まだ","もう","もう一度","もっと","よく","ゆっくりと","時々","ほか","など","より","全部","ほんとう","上","下","中","後ろ","外","そば","横","近く"]),
]


assigned = {}
for ui, (title, words) in enumerate(UNITS, start=1):
    for wd in words:
        assert wd in by_word, f"unit word not in data: {wd}"
        assert wd not in assigned, f"word assigned twice: {wd}"
        assigned[wd] = ui
assert len(assigned) == 674
for w in stage1:
    w["unit"] = assigned[w["word"]]

units_out = [{"no": i + 1, "title": t, "count": len(ws)} for i, (t, ws) in enumerate(UNITS)]
data = {"total": 674, "n_custom_examples": 674, "n_source_examples": 0,
        "units": units_out, "words": stage1}
json.dump(data, open("vocab_data_v42.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# review dump for the manual reading check
with open("readings_review_v42.txt", "w", encoding="utf-8") as f:
    for w in stage1:
        f.write(f"{w['word']}\t{w['example_ja']}\t{w['example_reading']}\n")
print("OK vocab_data_v42.json written; units:", [(u["no"], u["count"]) for u in units_out])

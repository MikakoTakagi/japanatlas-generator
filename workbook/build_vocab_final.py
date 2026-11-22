# -*- coding: utf-8 -*-
"""Stage 2 builder for Product 3: applies custom examples + reading overrides,
assigns themed units, emits vocab_data.json for the PDF generator."""
import json, sys
sys.path.insert(0, ".")
from vocab_custom import CUSTOM, READING_OVERRIDES
from sudachipy import Dictionary, SplitMode

stage1 = json.load(open("vocab_stage1.json", encoding="utf-8"))
by_word = {w["word"]: w for w in stage1}
assert len(by_word) == len(stage1) == 674

# --- integrity: no replacement chars anywhere ---
def scan(o, path=""):
    if isinstance(o, str):
        assert "�" not in o, f"U+FFFD at {path}: {o!r}"
    elif isinstance(o, dict):
        for k, v in o.items(): scan(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): scan(v, f"{path}[{i}]")
scan(stage1)

tok = Dictionary().create()

def sudachi_reading(sentence):
    parts = []
    for m in tok.tokenize(sentence, SplitMode.C):
        pos = m.part_of_speech()[0]
        rf = m.reading_form()
        h = "".join(chr(ord(c) - 0x60) if 0x30A1 <= ord(c) <= 0x30F6 else c for c in rf)
        if pos == "助詞":
            surf = m.surface()
            if surf == "は": h = "わ"
            elif surf == "へ": h = "え"
        parts.append(h)
    s = " ".join(parts)
    for p in "。、？！":
        s = s.replace(" " + p, p)
    return s

# --- gloss fixes adjudicated against JMdict during verification ---
GLOSS_FIX = {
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
}
for word, glosses in GLOSS_FIX.items():
    by_word[word]["meanings"] = glosses

# --- apply custom examples ---
n_custom = 0
for word, (ja, en) in CUSTOM.items():
    assert word in by_word, f"CUSTOM key not in data: {word}"
    w = by_word[word]
    w["example_ja"], w["example_en"] = ja, en
    w["example_src"] = "custom"
    n_custom += 1
for w in stage1:
    assert w["example_src"] in ("openjlpt", "custom"), w["word"]

# --- readings for every example ---
for w in stage1:
    if w["word"] in READING_OVERRIDES:
        w["example_reading"] = READING_OVERRIDES[w["word"]]
    elif w["example_src"] == "custom" or "example_reading" not in w:
        w["example_reading"] = sudachi_reading(w["example_ja"])
    # openjlpt ones already carry example_reading from stage 1

for w in stage1:
    w["example_reading"] = w["example_reading"].replace("わたくし", "わたし")

# --- themed units ---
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
    for w in words:
        assert w in by_word, f"unit word not in data: {w}"
        assert w not in assigned, f"word assigned twice: {w}"
        assigned[w] = ui
missing = [w for w in by_word if w not in assigned]
assert not missing, f"unassigned words: {missing}"
assert len(assigned) == 674

for w in stage1:
    w["unit"] = assigned[w["word"]]

units_out = [{"no": i + 1, "title": t, "count": len(ws)} for i, (t, ws) in enumerate(UNITS)]
data = {"total": 674, "n_custom_examples": n_custom,
        "n_source_examples": 674 - n_custom, "units": units_out, "words": stage1}
json.dump(data, open("vocab_data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK units:", [(u["no"], u["count"]) for u in units_out])
print("custom examples:", n_custom, "| source examples:", 674 - n_custom)

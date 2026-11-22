# 検証結果 — JLPT N5 Kanji Workbook v4

- PDF: workbook/japanese-kanji-n5-workbook-v4.pdf
- 生成: workbook/make_kanji_workbook_v4.py（v3生成系のコピー、出力名とフッター/著者を v4 に変更のみ）。データは修正済み kanji_data_v3.py をそのまま使用
- ページ数: 115（v3 と同一、構成変更なし）
- 収録漢字: 103字（v3 と同一セット・同一順序）

## v3 → v4 の差分（ページテキスト全量diffで確認）

変更ページは19ページのみ（フッターの版表記を除く）。内訳はチャート pp.3–5、練習ページ pp.7, 10, 22, 26, 27, 29, 32, 34, 37, 39, 43, 51, 54, 63, 76, 87。クイズ・解答キー・その他ページは無変更。

修正内容（デッキ外部チェックの指摘項目が全て反映されていることを確認）:
- 日: 意味 "day, sun, Japan" → "day, sun"（Japan 混入を除去）
- 会: 訓から あつ(まる) を除去 → あ(う), あ(わせる)
- 行: 訓に おこな(う) を追加
- 分: 訓に わ(かる) を追加、意味に "understand" を追加
- 後: 訓 のち, うし(ろ), うしろ → あと, のち, うし(ろ)
- 生: 訓に う(まれる), なま を追加
- 上: 訓に あ(がる), あ(げる), のぼ(る) を追加
- 四: 訓に よん を追加
- 金: 意味 "gold" → "gold, money"
- 入: 訓に い(れる) を追加
- 高: 意味の並び "tall, high, expensive" → "high, tall, expensive"
- 下: 訓に さ(がる), くだ(さる), お(りる) を追加
- 小: 例語1 小（しょう / shou / smallness）→ 小学校（しょうがっこう / shougakkou / elementary school）
- 百: 例語2 八百屋（やおや / yaoya / greengrocer）→ 三百（さんびゃく / sanbyaku / three hundred）
- 少: 例語「少ない」の英訳 "a few" → "few; little; not much"
- 足: 訓に た(す) を追加

## チェック結果
- データ全件突合: kanji_data_v3.py の全103字（音・訓・意味・画数・例語2件ずつ）を、修正後デッキの書き出し（hidden_files/CHECK-DECK-KANJI.txt）と全件比較 → 不一致 0件
- 旧誤りの残存チェック（PDFテキスト grep）: あつ(まる) / 八百屋 / やおや / smallness / "day, sun, Japan" → いずれも無し
- 修正文字列の存在チェック: 上記修正後の読み・意味・例語は全て PDF 内に存在
- 収録漏れチェック: 全103字・全例語が PDF 内に存在
- 書き順・画数: 生成時に KanjiVG と全103字照合（アサーション通過、画数一致）
- クイズ/解答キー: v3 からテキスト無変更（40 reading + 40 writing、v3 検証で照合済みの内容を継承）
- フォント: NotoSansJP / Helvetica、埋め込み v3 と同一構成
- 目視確認: p.7（日: "day, sun"）、p.54（小: 小学校 = elementary school）、p.63（百: 三百 = three hundred）

## エラー: 0件

**VERIFY PASSED**

## リスティング素材への影響と対応

変更ページが写っている素材を特定し、該当分のみ再生成済み（いずれも v4 PDF から再レンダリング、ページ番号は不変）:

| 素材 | 使用ページ | 判定 | 対応 |
|---|---|---|---|
| listing-images-kanji/chart.png | チャート pp.3–4 | 変更あり | **再生成済み**（make_listing_images_kanji_v4.py） |
| listing-images-kanji/practice.png | p.7（日 練習） | 変更あり（意味から Japan 除去） | **再生成済み** |
| listing-images-kanji/main.png | 表紙 p.1 | 変更なし | 据え置き（ハッシュ不変を確認） |
| listing-images-kanji/steps.png | p.105（駅） | 変更なし | 据え置き |
| listing-images-kanji/quiz.png | p.110 | 変更なし | 据え置き |
| listing-images-kanji/features.png | テキスト描画のみ | 変更なし | 据え置き |
| listing-images-kanji/sample1.png | p.84（車 練習） | 変更なし | 据え置き |
| listing-images-kanji/sample2.png | p.6（チャート最終ページ） | 変更なし（p.6 は差分対象外） | 据え置き |
| listing-images-kanji/sample3.png | p.113（Quiz 4） | 変更なし | 据え置き |
| videos/kanji-workbook-listing-video.mp4 | pp.21, 5, 112, 114 + 日アニメ | p.5（チャート）に変更あり（足の訓 た(す) 追加） | **再生成済み**（make_listing_video.py の kanji 設定を v4 PDF に更新）。6.1秒フレームで p.5 が v4 内容・フッター v4 であることを目視確認 |

Etsy への反映（納品ファイル差し替え、画像・動画の差し替え）は未実施 — 次工程で親が実施。

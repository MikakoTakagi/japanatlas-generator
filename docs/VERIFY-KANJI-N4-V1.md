# 検証結果 — JLPT N4 Kanji Workbook v1

- PDF: workbook/japanese-kanji-n4-workbook-v1.pdf
- 生成: workbook/make_kanji_workbook_n4.py（N5 v4 生成系を踏襲）。データは build_kanji_data_n4.py → kanji_data_n4.py
- ページ数: 196（想定 196）
- 収録漢字: 181字（KANJIDIC2 旧3級タグ181字 = 旧JLPT3級セット、新聞頻度順）
- セット根拠: hidden_files/PRODUCT6-SPEC.md（nihongokanji.com の旧出題基準リストと集合・順序とも完全一致を確認）

## チェック結果
- Pages: 196 (cover, how-to, 7 chart, 181 practice, 4 quiz, answer key, credits).
- Practice pages: all 181 pages carry header, readings, step labels 1..strokes, both example words and romaji.
- Chart: all ON/KUN/Meaning strings verified in full (no truncation).
- Kanji list: 181 kanji == KANJIDIC2 jlpt=3 set (frequency order), identical set+order to nihongokanji.com's old-spec N4 list; 0 overlap with the 103-kanji N5 (jlpt=4) set.
- Examples: 181x2 words, each containing its kanji, kana readings, romaji and glosses all well-formed.
- Stroke counts: KanjiVG == KANJIDIC2 == workbook data for all 181 kanji.
- Readings & meanings: all 181 kanji verified against KANJIDIC2 (every ON reading, KUN stem and English meaning matched).
- Romaji: converter agreement on 362/362 examples; mismatches (style variants in source data): []
- Quizzes: 40 reading + 40 writing items, all present in the answer key.
- Writing quiz: all QUIZ_PAIR_OVERRIDE pairs honoured where sampled.
- Credits: KanjiVG / KANJIDIC2 / JMdict / OpenJLPT / tanos lineage, with licence URLs for CC BY-SA 3.0, CC BY-SA 4.0 and the EDRDG licence.
- Fonts used: ['AAAAAA+NotoSansJP-Thin', 'AAAAAB+NotoSansJP-Thin', 'Helvetica']; all embedded: True.

## スポットチェック（データサンプル21字）

| 漢字 | ON | KUN | Meaning | 画数 |
|---|---|---|---|---|
| 同 | ドウ | おな(じ) | same, agree, equal | 6 |
| 業 | ギョウ, ゴウ | わざ | business, vocation, arts | 13 |
| 明 | メイ, ミョウ, ミン | あか(るい), あ(く), あ(ける) | bright, light | 8 |
| 首 | シュ | くび | neck | 9 |
| 都 | ト, ツ | みやこ | metropolis, capital, all | 11 |
| 院 | イン |  | Inst., institution, temple | 10 |
| 考 | コウ | かんが(え), かんが(える) | consider, think over | 6 |
| 使 | シ | つか(う) | use, send on a mission, order | 8 |
| 村 | ソン | むら | village, town | 7 |
| 料 | リョウ |  | fee, materials | 10 |
| 研 | ケン | と(ぐ) | polish, study of, sharpen | 9 |
| 待 | タイ | -ま(ち), ま(つ) | wait, depend on | 9 |
| 好 | コウ | この(む), す(く), よ(い) | fond, pleasing, like something | 6 |
| 写 | シャ, ジャ | うつ(す), うつ(る), うつ(し) | copy, be photographed, describe | 5 |
| 悪 | アク, オ | わる(い) | bad, vice, rascal | 11 |
| 赤 | セキ, シャク | あか, あか(い), あか- | red | 7 |
| 夏 | カ, ガ, ゲ | なつ | summer | 10 |
| 池 | チ | いけ | pond, cistern, pool | 6 |
| 堂 | ドウ |  | public chamber, hall | 11 |
| 洗 | セン | あら(う) | wash | 9 |
| 漢 | カン |  | Sino-, China | 13 |

## エラー: 0件

**VERIFY PASSED**

## 目視確認（レンダリング画像で確認済み）
- p.1 表紙: 「JLPT N4 - 181 Essential Kanji」、装飾漢字は本書収録のN4漢字（同事自民発者／地合市業方回）
- p.3 チャート: 全列が省略なしで表示（広・弱・台の長い文字列も6.5ptまで縮小して収まるよう生成系を調整済み）
- p.36 練習ページ（題・18画）: ステップ図18段・なぞり・自由練習・例語（問題／宿題）まで破綻なし
- p.196 クレジット: 全出典とライセンスURL（CC BY-SA 3.0 / 4.0、EDRDG licence）を明記

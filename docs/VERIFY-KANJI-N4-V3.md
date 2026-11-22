# 検証結果 — JLPT N4 Kanji Workbook v3

- PDF: workbook/japanese-kanji-n4-workbook-v3.pdf
- 生成: workbook/make_kanji_workbook_n4_v3.py（v2 生成系＋再チェック修正8項目）。データは build_kanji_data_n4.py → kanji_data_n4.py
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
- G: PDF Author and Creator are both 'JapanAtlas' (v1 was 'Kanji Workbook N4 v1' / 'anonymous').
- A: example glosses fixed for 30 words wherever they appear (incl. 計画 under both 画 and 計, 研究室 under both 研 and 室, 兄弟 under both 弟 and 兄, 運転 under both 運 and 転; sibling register tags removed; v3 adds 退院・運転・農民).
- B/D: examples replaced for 16 kanji （不・用・正・軽・早・門・重・有・暑・寒・都・味・終・起・急・冬）; okurigana modernised （終る→終わる, 起す→起こす).
- C: KUN readings added （明 あか(り)・あき(らか), 止 や(める), 通 かよ(う), 切 -き(り), 開 ひら(ける)) and reordered （持・待・乗 basic reading first).
- Removed strings （終る・起す・尊重・門戸・趣味・猛暑・寒冷・有能・(humble)・(logical) true・冬期・to leave hospital・to drive・farmers・classroom) are absent from the whole PDF.
- E: frozen quiz fixes verified - Quiz 1 #15 終わる, #16 家族 (replaces bare 不), #17 key accepts 'hiraku / aku'; Quiz 2 #8 体重, #13 校門, #14 味方 (book+N5 kanji only); Quiz 3 #19 室 = room/シツ, #20 屋 = roof/オク (v3 prompt corrections).
- v3: all 8 re-check items verified - glosses 退院=hospital discharge, 運転=driving （運・転）, 農民=farmer; 急 example 急ぐ (no bare kanji); 冬 example 冬休み （冬期 removed); Quiz 3 #19 室=room/シツ, #20 屋=roof/オク, #11 族=family group/ゾク; Quiz 4 #2 界=world (世界)/カイ.
- v3 diff: v2<->v3 page-text changes (footer version normalised) are confined to pp. [13, 55, 83, 94, 99, 177, 193, 194] = practice pages of 民・院・運・急・転・冬 plus Quiz 3/4 pages; expected [13, 55, 83, 94, 99, 177, 193, 194].
- F: step-label / '1. Trace the kanji' gap >= 4pt on all 181 practice pages (min 7.8pt; v1 measured 0.6pt); chart pages carry no ellipsis (明 KUN cell shrinks to 5.5pt and fits in full).
- Credits: KanjiVG / KANJIDIC2 / JMdict / OpenJLPT / tanos lineage, with licence URLs for CC BY-SA 3.0, CC BY-SA 4.0 and the EDRDG licence.
- Fonts used: ['AAAAAA+NotoSansJP-Thin', 'AAAAAB+NotoSansJP-Thin', 'Helvetica']; all embedded: True.

## スポットチェック（データサンプル21字）

| 漢字 | ON | KUN | Meaning | 画数 |
|---|---|---|---|---|
| 同 | ドウ | おな(じ) | same, agree, equal | 6 |
| 業 | ギョウ, ゴウ | わざ | business, vocation, arts | 13 |
| 明 | メイ, ミョウ, ミン | あか(るい), あか(り), あき(らか), あ(く), あ(ける) | bright, light | 8 |
| 首 | シュ | くび | neck | 9 |
| 都 | ト, ツ | みやこ | metropolis, capital, all | 11 |
| 院 | イン |  | Inst., institution, temple | 10 |
| 考 | コウ | かんが(え), かんが(える) | consider, think over | 6 |
| 使 | シ | つか(う) | use, send on a mission, order | 8 |
| 村 | ソン | むら | village, town | 7 |
| 料 | リョウ |  | fee, materials | 10 |
| 研 | ケン | と(ぐ) | polish, study of, sharpen | 9 |
| 待 | タイ | ま(つ), -ま(ち) | wait, depend on | 9 |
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

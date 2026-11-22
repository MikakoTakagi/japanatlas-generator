# VERIFY-VOCAB-V42 — JLPT N5 Vocabulary Workbook v4.2

Result: **VERIFY PASSED** (0 errors)

- Words: 674 (units: 20, sum of unit counts: 674)
- Examples: 674 original sentences written for this book (0 corpus/Tatoeba)
- Quiz questions checked: 280 (20 unit quizzes x10, 4 review tests x20; modes {'a': 128, 'b': 91, 'c': 61})
- PDF: 157 pages, US Letter, fonts embedded: 4

## Notes
- gloss near-misses needing adjudication: 6
-   GLOSS? 大勢: gloss 'many people' vs JMdict ['crowd of people', 'great number of people', 'in great numbers', 'crowd of people']
-   GLOSS? お祖父さん: gloss 'elderly man' vs JMdict ['grandfather', 'male senior-citizen', 'old man', 'grandfather']
-   GLOSS? おばあさん: gloss 'elderly woman' vs JMdict ['grandmother', 'old woman', 'female senior citizen', 'grandmother']
-   GLOSS? 下手: gloss 'not good at' vs JMdict ['unskillful', 'poor', 'awkward', 'imprudent']
-   GLOSS? 休み: gloss 'a day off' vs JMdict ['rest', 'recess', 'respite', 'vacation']
-   GLOSS? 留学生: gloss 'international student' vs JMdict ['overseas student', 'exchange student', 'overseas student', 'exchange student']
- examples passing via inflected stem: 108
- A1 tense agreement checked on 666 sentences
- A3 numeral/counter reading checks: 50 occurrences
- A4 katakana tokens checked: 112
- quiz questions checked: 280 (modes: {'a': 128, 'b': 91, 'c': 61})
- V4 choice-set/distractor-set uniqueness checked on 280 questions: 280 choice sets, 280 distractor sets, all unique
- V41 answer positions book-wide: {'a': 70, 'b': 70, 'c': 70, 'd': 70} of 280; Unit 14: [2, 3, 3, 2]
- B index adjacent pairs checked: 673
- V4 index movement vs v3 key: 32 entries changed position, of which 9 carry ー: コート, コーヒー, デパート, テープ, テーブル, テープレコーダー, パーティー, プール, ページ
- fonts used in text: ['NotoSansJP-Thin'] (all embedded)
- V42 page diff vs v4.1: non-credits pages changed: [3, 99, 100] (tokens limited to business->dress, (gojuon)->(gojuuon)); credits page rewritten as specified

## Change log (2026-11-22, v4.2 pass — credits wording + minor
unification only, after Claude's final confirmation of v4.1:
"no errors that should stop the sale")

- (1) Credits page (final page), OpenJLPT block replaced with a
  complete CC BY-SA 4.0 attribution: "Vocabulary selection adapted
  from the OpenJLPT JLPT N5 word list (community-maintained),
  licensed under CC BY-SA 4.0
  (https://creativecommons.org/licenses/by-sa/4.0/). This workbook
  is an adaptation: the words were re-organized into themed units,
  and all example sentences, translations, and exercises are
  original to this book. The JLPT publishes no official vocabulary
  list." No licence is claimed for this book itself.
- (2) Credits page, JMdict block now reads: "Readings and meanings
  were checked against JMdict, © the Electronic Dictionary Research
  and Development Group (EDRDG), used under the EDRDG Licence
  (https://www.edrdg.org/edrdg/licence.html). ..." The Example
  sentences / Sentence readings (SudachiPy, Apache 2.0) / Fonts
  (Noto Sans JP, OFL 1.1) / About blocks are unchanged verbatim
  (asserted in the verify suite; this book has no KanjiVG credit —
  that belongs to the kanji workbook).
- (3) Spelling: "gojuon" -> "gojuuon" in the how-to index note
  (physical p.3); the index head note already used "gojuuon".
  Verified: regex gojuon(?!u) finds nothing in the book.
- (4) ワイシャツ: gloss "business shirt" -> "dress shirt", matching
  its example translation "The dress shirt is white." (data-level
  GLOSS_FIX in build_vocab_v42.py; MANDATED in the verifier). The
  two quiz choices that carried the old gloss follow automatically.
- Scope proof (verify section 11): the v4.2 source data differs
  from v4.1 ONLY in the ワイシャツ gloss; pagination is identical
  (157 pages; unit/section/review start pages all equal to v4.1);
  the per-page token diff against the v4.1 PDF is confined to
  physical pages 3, 99, 100 (tokens business->dress and
  (gojuon)->(gojuuon) only) plus the credits page. Body text,
  quizzes and the index are otherwise byte-identical in extracted
  text. The credits page was also rendered and visually checked:
  all six blocks fit on the page, no overflow.
- Pipeline: build_vocab_v42.py -> vocab_data_v42.json;
  make_vocab_workbook_v42.py -> japanese-vocab-n5-workbook-v4.2.pdf
  (+ quiz_data_v42.json / generation_info_v42.json);
  verify_vocab_v42.py (v4.1 suite + section 11).

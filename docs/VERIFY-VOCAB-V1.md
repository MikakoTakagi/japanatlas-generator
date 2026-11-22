# VERIFY-VOCAB-V1 — JLPT N5 Vocabulary Workbook v1

Result: **VERIFY PASSED** (0 errors)

- Words: 674 (units: 20, sum of unit counts: 674)
- Examples: 504 screened OpenJLPT/Tatoeba + 170 hand-written
- Quiz questions checked: 280 (20 unit quizzes x10, 4 review tests x20)
- PDF: 157 pages, US Letter, fonts embedded: 4

## Notes
- examples passing via inflected stem: 130
- quiz questions checked: 280
- fonts used in text: ['NotoSansJP-Thin'] (all embedded)

## Adjudication & visual-check log (2026-11-22)
- JMdict check runs against the full JMdict 3.6.2 file, unioned across every
  entry sharing a word's form (e.g. コート coat/court, 私 わたし/わたくし,
  せっけん soap vs 節倹). 18 glosses were corrected to JMdict wording during
  verification (遊ぶ, いる, お酒, お弁当, おまわりさん, かける, 差す, 乗る,
  ごめんなさい, いただきます, はじめまして, 文章, 町, 私, どちら, 開く,
  曇る, 困る, 分かる — final run: 0 gloss near-misses).
- Example screening: 603 source sentences auto-accepted (length / no digits /
  containment), then ALL 603 were read by hand; 99 were rejected (sense or
  reading mismatch, loose translation, too advanced, unsafe) and replaced,
  together with the 71 auto-rejects, by 170 hand-written pattern sentences.
  Example readings: SudachiPy (SudachiDict-core), hand-corrected in 25 cases
  (e.g. 四月 しがつ, 二十日 はつか, 八つ やっつ, 三十分 さんじゅっぷん);
  私 is normalised to わたし in reading lines.
- Quiz integrity: distractors with the same meaning string as the target are
  excluded (e.g. ください vs お願いします, both "please"); all 280 keyed
  answers re-derived from the word data by the verifier.
- Visual check (rendered pages): cover, how-to, contents, unit list pages
  (Units 1 and 4), Unit 1 quiz, Review Test 1–5, answer key, index, credits —
  no clipped or overlapping text; furigana sits correctly above kanji
  segments; writing-practice boxes align with each headword. Two rendering
  bugs found and fixed during the check (headword colour inheritance,
  practice-box x-advance) and one layout overflow (quiz pages moved to a
  two-column layout; margin scan is part of the verifier).

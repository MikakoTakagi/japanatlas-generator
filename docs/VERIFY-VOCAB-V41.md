# VERIFY-VOCAB-V41 — JLPT N5 Vocabulary Workbook v4.1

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

## Adjudication & fix log (2026-11-22, v4.1 pass from the Claude
final check of v4 — two required fixes, one optional)

- (1) Index head note replaced with the full rule, verbatim: "Words
  are listed in Japanese dictionary order (gojuuon), with katakana
  sorted as hiragana. Dakuten and handakuten marks are ignored, small
  kana (っ, ゃ, ゅ, ょ, etc.) are treated as full-size, and the
  long-vowel mark ー is ignored." The v4 wording omitted handakuten,
  small kana and the katakana treatment. The index ORDER is unchanged
  (all 673 adjacent pairs re-verified; movement vs the v3 key is the
  same 32 entries as v4). Verified present verbatim on the first index
  page (whitespace-normalised match) and visually — the note now wraps
  to two lines and the first column starts clear of it.
- (2) ページ counter reading: the example reading was ひゃっページ
  (ungeminated katakana counter); it is now ひゃっ ぺーじ as its own
  hiragana token, and the A3 counter table requires the flat form
  ひゃっぺーじ on every 百ページ occurrence (the old flat form is on
  the forbidden list). A4 (katakana retention) carries a documented
  single-token exemption for this entry. Visually confirmed on p.65.
- (3) 一月 example: 彼は一月間ここにいます。/ ひとつきかん was
  unnatural; replaced with 彼は一月ここにいます。/ かれ は ひとつき
  ここ に い ます。English unchanged ("He will be here for one
  month."). The v3-era C check that REQUIRED 一月間 was superseded by
  exact-match V41 checks (sentence, reading, and ひとつきかん absent).
  Visually confirmed on p.31, note (ichigatsu = January vs hitotsuki)
  intact.
- (4, optional) Quiz answer positions rebalanced: the generator now
  shuffles distractors and inserts the correct choice into a
  least-used slot (rng tie-break), tracked book-wide. Result: exactly
  70/70/70/70 across the 280 questions (25% each); Unit 14 went from
  7/10 at a to [2, 3, 3, 2]; the verifier caps any unit quiz at 5 and
  any review test at 10 per slot. Answer keys were regenerated from
  the new placements and re-verified end to end: keyed answers
  re-derived by mode, no multiple-correct, 280 choice sets and 280
  distractor sets still all unique, prompts still globally unique.
- Gloss near-misses (6) — identical to v2/v3/v4 and adjudicated there
  as deliberate beginner curation, not errors. No new warnings.
- Page count unchanged: 157 pages; pagination identical to v4 (unit
  and section starts unchanged), so the listing images (674 words /
  157 pages) need no change. PRODUCT3-LISTING.md synced to v4.1.

# VERIFY-VOCAB-V4 — JLPT N5 Vocabulary Workbook v4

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
- B index adjacent pairs checked: 673
- V4 index movement vs v3 key: 32 entries changed position, of which 9 carry ー: コート, コーヒー, デパート, テープ, テーブル, テープレコーダー, パーティー, プール, ページ
- fonts used in text: ['NotoSansJP-Thin'] (all embedded)

## Adjudication & fix log (2026-11-22, v4 final pass from the Claude
conditional pass of v3 — index 「ー」 ordering was the only substantive
remaining point)

- Index sort key replaced: primary key = reading with dakuten/
  handakuten stripped, small kana normalised to full size, and the
  long-vowel mark ー REMOVED; the original reading breaks ties
  (e.g. コート sorts as こと, コーヒー as こひ, ページ as へし).
  Verified on ALL 673 adjacent pairs (0 inversions) plus named pairs
  (コート<今年, 御飯<コーヒー, では<デパート, パーティー<花,
  ページ<下手) and the ふる tie-break (降る before プール).
  32 entries changed position vs the v3 key: the 9 words carrying ー
  (コート, コーヒー, テープ, テーブル, テープレコーダー, デパート,
  パーティー, プール, ページ) plus 23 knock-on shifts of their
  neighbours. The ordering rule is now printed at the head of the
  index (verified present on the first index page and visually).
- Minor fixes taken in: (1) 一月 gains a note in the same format as
  一日: "(usually read いちがつ, ichigatsu, and means January; read
  ひとつき, it means one month)" — visually confirmed on p.31.
  (2) 呼ぶ example translation -> "I'll invite my friend over."
  (かける keeps "I'll call my friend."). (3) 頭/鼻 examples replaced
  so the translation names the headword meaning: 頭 = 彼の頭は
  大きいです。/ "His head is big." （頭が痛いです。 was already 痛い's
  own example — "I have a headache." — so it could not be reused);
  鼻 = 鼻が痛いです。/ "My nose hurts." (4) Romaji legend (p.2) gains
  the こんにちは/こんばんは "wa" sentence. (5) 何 headword entry now
  shows both readings via its note "(two readings: なん, nan, and
  なに, nani)". (6) Quiz generation now enforces globally unique
  distractor sets: v3 had TWO collisions (U13 Q3/Q9 identical reading
  distractors — the reported one — and U19 Q1/Q6 identical gloss
  distractors); v4 re-verified all 280 questions: keyed answers
  re-derived, no multiple-correct, 280 choice sets and 280 distractor
  sets all unique. (7) おじさん: checked against the OpenJLPT source
  list (sources/vocab-n5.csv, 674 rows) — it is NOT a headword there
  (it appears only inside カメラ's source example sentence), so the
  word list is unchanged at 674.
- Gloss near-misses (6) — identical to v2/v3 and adjudicated there as
  deliberate beginner curation, not errors. No new warnings.
- Visual check (rendered pages): how-to p.2 (romaji sentence, no
  overflow), index p.151 (rule note at the head, entries clear of the
  footer), index p.152 (コート between コップ and 今年; コーヒー after
  御飯, before コピーする), 一月 entry p.31 (note fits the meaning
  line), 何 entry p.138, 頭 entry p.46 — no clipped or overlapping
  text anywhere.
- Page count unchanged: 157 pages; pagination identical to v3
  (unit/section starts unchanged). Listing images need no change
  (674 words / 157 pages); PRODUCT3-LISTING.md synced to v4.

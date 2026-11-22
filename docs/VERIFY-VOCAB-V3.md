# VERIFY-VOCAB-V3 — JLPT N5 Vocabulary Workbook v3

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
- B index adjacent pairs checked: 673
- fonts used in text: ['NotoSansJP-Thin'] (all embedded)

## Adjudication & fix log (2026-11-22, v3 rebuild from the ChatGPT/Claude re-check of v2)

- Gloss near-misses (6) — identical to v2 and adjudicated there as
  deliberate beginner curation, not errors （大勢 "many people";
  お祖父さん/おばあさん "elderly man/woman"; 下手 "not good at";
  休み "a day off"; 留学生 "international student"). No NEW gloss
  warnings were introduced by the v3 gloss changes （いただきます/
  ごちそうさま meal-expression notes, こそあど あれ/それ/その,
  どっち, どの, 狭い "narrow; small, cramped" all pass JMdict matching).
- A1 tense agreement (new full check, 666 classifiable sentences):
  exactly the 3 flagged sentences were wrong and are fixed
  （毎年・三日・四日 — non-past Japanese, past-tense reading). No other
  instances existed.
- A2 context reading: 国 read こく in 先月・毎年 examples -> くに (2).
- A3 numeral+counter table (new full check, 50 occurrences): fixes —
  九時 きゅうじ->くじ x3 （九・銀行・授業）, 三階 さんかい->さんがい,
  百ページ ひゃくぺーじ->ひゃっページ, この箱 このばこ->このはこ,
  何を なんを->なにを, 何か なんか->なにか, 日本 にっぽん->にほん x6
  （いつ・一昨年・食べ物・初めて・飛行機・来年）. All other attested
  numeral+counter readings (50 occurrences) were already correct.
- A4 katakana preservation (new full check, 112 tokens): the reading
  generator no longer hiragana-ises katakana words; 111 example
  sentences were affected and now keep katakana （パーティー, バス,
  テスト...). 10 legacy reading overrides that contained hiragana-ised
  katakana （かれー/かっぷ/てにす/ぱーてぃー/どあ/てすと/けーき) were
  rewritten; the A4 check caught 3 of them （テスト in 明日・二日,
  ケーキ in 四つ） that the external reviewers had not named.
- B index: sort key replaced with true dictionary order (primary key
  ignores dakuten/handakuten and normalises small kana; original string
  breaks ties). Verified on ALL 673 adjacent pairs (0 inversions) plus
  the named pairs （外国<漢字, 一緒<いつも, いつ<一緒, お祖父さん<教える）.
  Long-entry layout: index entries now shrink to fit, so
  テープレコーダー no longer touches its reading / U7 label
  (visually confirmed on p.153).
- C glosses/examples: 遅い example translation -> "The bus is slow.";
  一緒 -> "I'll go with you."; いただきます/ごちそうさま now
  distinguished (said before/after eating); あれ "that over there",
  それ/その "that (near you)", どっち "which (of two); which way",
  どの "which" + before-a-noun note; 狭い gains "small, cramped";
  一月 example replaced with 一月間 (unambiguous duration), 年 example
  replaced with one using とし, 家庭 example replaced with a natural
  sentence.
- D quizzes: reading questions are no longer generated for kana-only
  words; the 22 defective questions became meaning questions
  (modes now a=128, b=91, c=61; total still 280, all re-verified:
  keyed answers re-derived, no multiple-correct, no duplicate prompts).
- E contents now lists all 4 review tests with page numbers
  (p.45 / 79 / 113 / 148 — verified against the pages themselves);
  credits "Sentence readings" wording now describes the automated
  verification actually performed (no sentence-by-sentence claim).
- Headword-reading containment check exemption added for 九 (its
  example's 九時 is read くじ, verified by the A3 table), alongside
  the existing 年 exemption.
- Visual check (rendered pages): contents (4 review tests listed),
  index p.153 （テープレコーダー row separated; dictionary order),
  credits (new wording) — no clipped or overlapping text.
- Page count unchanged: 157 pages. Listing images need no change
  (674 words / 157 pages); PRODUCT3-LISTING.md synced to v3.
- Index position changes vs the v2 key: 291 of 674 entries moved to their correct dictionary-order positions.

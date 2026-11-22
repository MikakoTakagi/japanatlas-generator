# OSS調査レポート 第2弾 — Anki／上位JLPT／アクセント／活用／頻度

- 調査日: 2026-11-22（各リポジトリページを同日取得・目視確認）
- 対象: Etsy日本語学習商品ライン（JapanAtlas）の拡張。既存棚卸し `OSS-SURVEY.md`（2026-11-19/20）と重複するものは「前回調査済み」と明記し、新規候補を中心に記録する。
- ライセンスは各リポジトリの **LICENSEファイルの実在とGitHub表示／READMEのライセンス節を目視** して確認したもののみ「確認済み」とする。確認できなかったものは「不明＝使わない」に分類する。
- 本書はライセンスの実務メモであり、法的助言ではない。販売物へ組み込む際は各ライセンス本文を最終確認すること。
- 採用線引き: MIT/Apache/BSD/CC BY/CC BY-SA は可。GPLは不可。AGPLは要注意。CC BY-NC（NonCommercial）は商用販売に使えないため不可。

---

## 1. Ankiデッキ生成

| 名称 | URL | スター | 最終更新目安 | ライセンス（目視確認） | 何に使えるか | 組み込みコスト |
|---|---|---|---|---|---|---|
| **genanki** | https://github.com/kerrickstaley/genanki | 2,823 | リリース 0.13.1（2023-11）、main へのコミットは継続（137コミット）。対象仕様（.apkg形式）が安定しており陳腐化リスクは低い | **MIT**（ルートに `LICENSE.txt` 実在、GitHub判定 MIT） | Pythonから .apkg を直接生成。モデル（カード様式）・ノート・デッキ・メディアを定義でき、GUIDを固定すれば再生成時に購入者の学習履歴を引き継ぐ更新が可能。**今回これを組み込み済み**（第2部参照） | 低。pip install のみ。既存の検証済みデータ（Pythonモジュール）をそのまま流し込める |
| Anki 本体ライブラリ（Ankitects/anki） | https://github.com/ankitects/anki | 大規模 | 活発 | **AGPL-3.0-or-later**（要注意。前回調査のPyMuPDFと同様、配布・サービス化で効く） | 公式実装で .apkg の読み書きが最も正確 | 採用しない。genanki（MIT）で生成し、検証はSQLite直読みで足りる |
| open-anki-jlpt-decks の生成方式 | https://github.com/jamsinclair/open-anki-jlpt-decks | 251 | 126コミット、リリース5件。更新は緩やか | **MIT**（ルートに `LICENSE` 実在、GitHub判定 MIT）。ただし収録データは tanos（Jonathan Waller）由来で **CC BY** の帰属が必要 | CSV→.apkg 生成スクリプトの実装例として参考になる。データ自体は下記 §2 | 参考のみ。自前パイプラインは genanki 直書きの方が単純 |

## 2. JLPT N4以上の語彙・漢字リスト（OpenJLPT以外）

前提（前回調査どおり）: JLPT公式リストは2010年以降非公開で、流通リストはほぼ全て Jonathan Waller（tanos.co.uk、**CC BY**）のコミュニティリストが源流。商品説明では「目安」と明記する運用は継続。

| 名称 | URL | スター | 最終更新目安 | ライセンス（目視確認） | 何に使えるか | 組み込みコスト |
|---|---|---|---|---|---|---|
| **stephenmk/yomitan-jlpt-vocab** | https://github.com/stephenmk/yomitan-jlpt-vocab | 142 | リリース12件、65コミット。2025年も更新あり（第三者調査で Active 確認） | **CC BY-SA 4.0**（ルートに `LICENSE.txt` 実在、GitHub判定 CC BY-SA 4.0） | Wallerリストの各語を **JMdictのエントリID（ent_seq）に紐付け済み**。当方の検証パイプライン（JMdict全数照合）とそのまま噛み合い、N4〜N1の語彙・漢字商品を作る際のレベル付けデータとして最も精度が高い。表記も一般的な形に正規化済み（例: 歯磨→歯磨き） | 低〜中。Yomitan辞書形式（JSON zip）からレベルタグを抽出する変換が要るが、JMdict側は既存資産がある |
| **jamsinclair/open-anki-jlpt-decks** | https://github.com/jamsinclair/open-anki-jlpt-decks | 251 | 上記 | リポジトリ **MIT**（`LICENSE` 実在）。データは tanos 由来 **CC BY**（帰属表示） | N1〜N5の語彙CSV（表記・読み・英訳つき）がそのまま手に入る。N4語彙ワークブックの叩き台として最速。ただし英訳は当方の基準（初学者向けに1〜2訳へ精選）で再検証が必須 | 低。CSVを直接読める。ただし品質検証は自前で全数実施する前提 |
| **Bluskyo/JLPT_Vocabulary** | https://github.com/Bluskyo/JLPT_Vocabulary | 30 | 2025-05作成、30コミット、リリース6件 | リポジトリ **MIT**（`LICENSE` 実在、GitHub判定 MIT）。データは tanos **CC BY** とREADME明記 | tanosの語彙・漢字リストを JSON/CSV 化したもの（raw版と cleaned版）。open-anki-jlpt-decks と同じ源流の別ミラーで、相互の突合（差分チェック）に使える | 低。ただし単独の正本にはせず、突合用に留める |
| vitalii-bekshnev/jlpt-anki-decks | https://github.com/vitalii-bekshnev/jlpt-anki-decks | 3 | 2026-02作成、月次自動生成 | **不明＝使わない**。ルートに LICENSE ファイルが無く、GitHubのライセンス判定も無し。READMEの License 節は派生元（JMdict/Kanjidic2/Tatoeba）の帰属のみで、自リポジトリのライセンスが定められていない | JMdictから頻度ティア付きデッキを自動生成する仕組み自体は参考になるが、コード・生成物の流用はしない | —（不採用） |
| 5mdld/anki-jlpt-decks（参考） | https://github.com/5mdld/anki-jlpt-decks | 未取得 | — | **CC BY-NC 4.0**（DeepWiki経由で確認、LICENSE目視は未実施） | NonCommercial のため **Etsy販売には不可**。競合デッキの構成（レベル×重要度カテゴリ）の参考のみ | —（不採用） |

## 3. ピッチアクセントデータ

| 名称 | URL | スター | 最終更新目安 | ライセンス（目視確認） | 何に使えるか | 組み込みコスト |
|---|---|---|---|---|---|---|
| Kanjium | https://github.com/mifunetoshiro/kanjium | 約350 | 低頻度（データ安定） | **CC BY-SA 4.0** | **前回調査済み**。accents.txt 124,137語が本命である点は変わらず。再掲のみ | 低（TSV→JSON変換） |
| jkindrix/japanese-language-data の pitch-accent.json | https://github.com/jkindrix/japanese-language-data | 11 | §4参照 | データセット全体 **CC BY-SA 4.0**（下記 §4）。中身は Kanjium accents.txt のJSON化（124,011件）＋Wiktionary補完（12,788件、CC BY-SA 4.0） | Kanjiumを自前でTSV処理する代わりに、JMdictエントリと相互リンク済みのJSONとして取得できる。語彙デッキ/ワークブックへのアクセント併記に | 低。ただし新興リポジトリのためバージョン固定（ピン留め）して使う |
| Ajatt-Tools/PitchAccent | https://github.com/Ajatt-Tools/PitchAccent | 7（このフォーク） | **アーカイブ済み**（Public archive） | コード **AGPL-3.0**（`LICENSE` 実在、GitHub判定 AGPL-3.0）。さらに同梱データに **NHK日本語発音アクセント辞典由来データ** を含み、権利関係が別途不明 | **採用しない**。AGPL＋出典不明データの二重のリスク。Kanjium単体で代替できる | —（不採用） |
| ja-pitch-accent（npm） | https://www.npmjs.com/package/ja-pitch-accent | —（npm） | 1.4.1（直近公開） | **要確認＝現時点では使わない**。データは 10ten Japanese Reader 由来で、本調査ではデータライセンスの一次確認が取れなかった | ブラウザ側でアクセント表示HTMLを生成する部品としては有望。使うなら 10ten 側のデータライセンス確認が先 | 未確認のため保留 |

## 4. 動詞活用データセット

| 名称 | URL | スター | 最終更新目安 | ライセンス（目視確認） | 何に使えるか | 組み込みコスト |
|---|---|---|---|---|---|---|
| **jkindrix/japanese-language-data**（conjugations.json） | https://github.com/jkindrix/japanese-language-data | 11 | 2026-04作成、166コミット、リリース12件と活発。ただし新興・小規模で、文法データは全件 `review_status: draft`（ネイティブ未検証）と自ら明記 | **CC BY-SA 4.0**（ルートに `LICENSE` 実在。GitHub自動判定は NOASSERTION だが、README・リポジトリ説明で「CC-BY-SA 4.0 dataset」と明示し ATTRIBUTION.md も同梱） | **conjugations.json: 動詞・形容詞 3,511語の活用表**（五段の特殊型 v5k-s/v5u-s/v5aru/v5r-i、する動詞、い形容詞、不規則いい、な形容詞まで）。JMdictから機械生成された活用形は規則性が高く、当方のJMdict照合で検証可能。「動詞活用ワークブック／活用デッキ」の素材として最有力。同じリポジトリに JLPT分類（11,099件）、頻度（複数コーパス由来）、ふりがな整列（JmdictFurigana由来 28,920件）も統合済み | 中。活用表はJMdict品詞タグからの再生成と比較検証してから使うこと。**文法解説（grammar.json 595件）は draft のため商品にそのまま使わない** |
| Bel-Shazzar/JapaneseVerbConjugator | https://github.com/Bel-Shazzar/JapaneseVerbConjugator | 4 | フォーク。リリース14件（PyPI: japanese-verb-conjugator-v2） | **BSD**（ルートに `LICENSE` 実在。GitHub自動判定は NOASSERTION だが README の License 節が BSD と明記）。依存 romkan も BSD | Pythonの活用生成ライブラリ（13種の基本形×時制/丁寧/肯定否定）。JMdictの品詞タグ（v5k等）を渡せば活用形を生成できるため、conjugations.json の **検証側（独立実装との突合）** に最適。自前生成＋これで突合、の二重化ができる | 低。pip install 可能。規模が小さいので過信せず突合用途に限定 |
| J-UniMorph（cl-tohoku） | https://github.com/cl-tohoku/J-UniMorph | 9 | 2024-01作成、25コミット。データは論文（NAACL 2024）公開時のもの | **CC BY 4.0**（ルートに `LICENSE.txt` 実在、GitHub判定 CC BY 4.0、READMEにも明記） | 動詞を中心に **12,687の活用形** をUniMorphスキーマ（意味素性ラベル付き）で収録。1語あたり平均118形と網羅性が高い。学術品質で、活用ワークブックの「形の網羅」チェックや上級者向け商品に | 中。TSV形式（原形＋活用形＋素性ラベル）で、教材用に整形する変換が必要。収録語彙は頻度選別済みだがN5〜N4中心ではない |
| （基盤）JMdictの品詞タグ | 既存資産（jmdict-simplified） | — | 週次更新 | EDRDGライセンス／CC BY-SA 4.0（前回調査済み） | v1/v5k/v5r 等の動詞クラス自体はJMdictに既にある。活用形は規則生成できるため、「データセットを買う」より「JMdictタグ＋生成＋突合」が当方の検証方式と合う | 既存 |

## 5. 日本語単語頻度リスト

| 名称 | URL | スター | 最終更新目安 | ライセンス（目視確認） | 何に使えるか | 組み込みコスト |
|---|---|---|---|---|---|---|
| **wordfreq**（rspeer） | https://github.com/rspeer/wordfreq | 1,771 | **SUNSET宣言あり**。データは2021年頃のスナップショットで今後更新されない見込み（コードの包装更新のみ） | コード **Apache-2.0**（`LICENSE.txt` 実在。v3.0.3でMITから変更）、同梱データ **CC BY-SA 4.0**（README・NOTICE.md 明記。GitHub自動判定は混在のため NOASSERTION） | 日本語（MeCab連携）を含む多言語の Zipf 頻度を Python から引ける。語彙商品の **収録順・ユニット分けの優先順位付け** に即利用可。データが固定されている点は「順位付け」用途ではむしろ安定 | 低。pip install（日本語は mecab 連携が必要）。頻度値そのものを商品に転載する場合は CC BY-SA の帰属・継承に注意 |
| **FrequencyWords**（hermitdave） | https://github.com/hermitdave/FrequencyWords | 1,593 | コミット27件と低頻度（データは2018年版が現行） | コード **MIT**／コンテンツ **CC BY-SA 4.0**（`LICENSE` 実在、GitHub判定 MIT、README の License 節に二重ライセンスを明記）。出典は OpenSubtitles 2018 | `ja_50k.txt` 等、日本語の出現回数リストがファイルで直接手に入る。字幕コーパス由来なので **会話寄りの頻度** になり、学習者向け語彙の優先順位付けに向く。wordfreq との突合にも | 低。テキストファイルをそのまま読める |
| jkindrix/japanese-language-data の頻度ファイル群 | https://github.com/jkindrix/japanese-language-data | 11 | §4参照 | **CC BY-SA 4.0**（§4と同じ） | 字幕（FrequencyWords経由 8,598語）／Web（Leeds 11,050語）／Wikipedia（14,553語）／Tatoeba由来（14,647語）など **コーパス別に分かれた頻度** が JMdict語彙にマッチ済み。「会話で使う順」「読む順」を出し分けられる | 低。JSON取得のみ |
| BCCWJ-LUW 頻度（Yomitan辞書ミラー等） | https://github.com/toasted-nutbread/yomichan-bccwj-frequency-dictionary | 未取得 | — | **要注意＝使わない**。原データは国立国語研究所（NINJAL）の著作物で、BCCWJ自体の利用条件が別途ある。ミラー側の再配布ライセンスが明確でない | 頻度データとしての質は高いが、販売物への組み込みは原典の利用条件確認が取れるまでしない | —（保留） |

## 6. その他（Etsy商品に転用できそうなもの）

| 名称 | URL | スター | ライセンス（目視確認） | 何に使えるか | 注意 |
|---|---|---|---|---|---|
| **Jitendex**（辞書データ配布物） | https://jitendex.org ／ リポジトリ https://github.com/Jitendex/Jitendex | 553 | 辞書データは **CC BY-SA 4.0**（配布物の帰属表示で確認。JMdictを整形し、例文・ふりがな位置情報まで含む）。**ただしリポジトリのビルドコードは AGPL-3.0**（`COPYING` 実在、GitHub判定 AGPL-3.0）＝要注意 | JMdictの「読みにくさ」を解消した学習者向け辞書データ。語彙ワークブックの英訳精選や例文の素材として、JMdict生データより扱いやすい。使うのは **jitendex.org 配布の辞書ファイル（CC BY-SA）** に限り、ビルドコードには触れない | データとコードでライセンスが違う。混同しないこと |
| Kanji alive データ（japanese-kanjialive） | https://github.com/dvdantunes/japanese-kanjialive | 未取得 | **CC BY 4.0**（プロジェクトのクレジット表示で確認。LICENSEファイル目視は未実施のため、採用時は要追加確認） | 漢字の読み・意味・部首などの教材データ一式。Kanji alive は教育機関向け漢字学習アプリで、データの教材品質が高い | 媒体ファイル（音声・画像）は別条件の可能性があるため、テキストデータのみを対象に再確認してから |
| ts-fsrs 等の FSRS 実装 | https://github.com/open-spaced-repetition | — | fsrs4anki は MIT（検索結果で確認。個別リポジトリのLICENSE目視は未実施） | 将来のWeb学習サービス（事業B）で間隔反復スケジューリングを実装する際の本命。EtsyのPDF/デッキ商品には直接は効かない | 事業B着手時に再調査 |

---

## 採用候補 Top（今回の結論）

### 1位: genanki（MIT） — 本日組み込み済み
検証済みデータから .apkg を量産できるようになり、既存3商品すべてに「Ankiデッキ版／おまけデッキ」という派生商品・バンドル強化が可能になった。ライセンスは MIT で生成物に何の条件も及ばない。実装と検証結果は本レポート末尾（第2部）参照。

### 2位: stephenmk/yomitan-jlpt-vocab（CC BY-SA 4.0）
N4以上の展開のボトルネックは「レベル付けの正確さ」。WallerリストをJMdictエントリIDに紐付け済みのこのデータは、当方の全数照合パイプラインとそのまま接続でき、N4語彙・N4漢字の商品化を OpenJLPT とは独立した経路で進められる。OpenJLPT との突合による二重チェックも可能。

### 3位: jkindrix/japanese-language-data（CC BY-SA 4.0）
活用表（3,511語）＋ピッチアクセント＋頻度＋JLPT分類が1リポジトリに統合され、「動詞活用ワークブック」「アクセント併記デッキ」など新カテゴリの素材が一括で揃う。弱点は新興・小規模（スター11、2026年開始）なことと、文法解説が未検証 draft なこと。**活用表のような機械生成データに限定し、バージョンを固定して自前検証を通してから使う** のが条件。

### 次点: wordfreq（Apache-2.0／データ CC BY-SA 4.0）＋ FrequencyWords（MIT／CC BY-SA 4.0）
語彙の収録順・ユニット順の優先順位付けにすぐ効く。SUNSET済みでデータは固定だが、順位付け用途では問題にならない。2源突合で偏りを抑える。

---

## 第2部: genanki 組み込み結果（2026-11-22 実施）

- ライブラリ: genanki 0.13.1 を `workbook/.venv` に pip install（MIT、生成物に条件なし）
- 生成スクリプト: `decks/make_decks.py`（モデルID・デッキIDは固定定数、ノートGUIDは文字から導出。再生成→再インポートで購入者の学習履歴を引き継いで更新できる）
- 検証スクリプト: `decks/verify_decks.py`（.apkg を zip として開き、collection.anki2 を SQLite で読み、全ノートの全フィールドをソースデータと突合）

| デッキ | ファイル | 内容 | 検証結果 |
|---|---|---|---|
| かなデッキ | `decks/japanese-kana-flashcards.apkg`（約70KB） | 全92文字（ひらがな46＋カタカナ46）。表=文字、裏=読み・ローマ字・画数・例単語（単語/ローマ字/英訳）。データ源: `workbook/make_workbook_v1.py` の検証済みテーブル（かなワークブックv3と同一データ） | **92ノート/92カード、全フィールドがソースと一致、重複なし — VERIFY PASSED** |
| N5漢字デッキ | `decks/japanese-kanji-n5-flashcards.apkg`（約94KB） | 103字。表=漢字、裏=音読み・訓読み・意味・画数・例単語2つ。データ源: `workbook/kanji_data_v3.py`（VERIFY-KANJI-V3 通過済みデータ） | **103ノート/103カード、全フィールドがソースと一致、重複なし — VERIFY PASSED** |

- 新規データは作っていない（全フィールドが既存の検証済みデータファイル由来）。
- デッキの説明文には出典クレジットを明記（KanjiVG CC BY-SA 3.0／KANJIDIC2・EDRDG CC BY-SA 4.0／JLPTレベルはコミュニティリスト由来で公式リストではない旨）。
- Etsy出品はしていない（出品判断は親側）。出品時は「ワークブック＋Ankiデッキ」のバンドル、またはデッキ単体の低価格商品／おまけ、が想定形。

## 次に組み込めそうなOSS（提案）

1. **yomitan-jlpt-vocab（CC BY-SA 4.0）で N4 語彙・漢字商品に着手** — JMdict ent_seq 紐付け済みのため既存の全数照合パイプラインに直接接続できる。OpenJLPT（N4: 語彙630・漢字169）との突合で二重チェックも可能。
2. **jkindrix/japanese-language-data の conjugations.json（CC BY-SA 4.0）＋ JapaneseVerbConjugator（BSD）で動詞活用商品** — 片方で生成、片方で突合する二重化が可能で、当方の「検証してから売る」方式に合う。新規カテゴリ（活用ワークブック＋活用デッキ）の素材になる。
3. **Kanjium accents.txt（CC BY-SA 4.0、前回調査済み）で語彙デッキにピッチアクセントを併記** — 今回作った genanki パイプラインにフィールドを1つ足すだけで、語彙ワークブックのAnki版の付加価値になる。
4. **wordfreq／FrequencyWords で語彙の収録順を頻度順に再編** — N4以降の語彙商品でユニット順・収録順の根拠として使える（順位付け用途のみ、頻度値の転載はしない）。


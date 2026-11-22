# japanatlas-generator

Etsyショップ **JapanAtlas**（日本語学習デジタル商品）の全商品生成コードのバックアップ・リポジトリです。
販売中の商品PDF・Ankiデッキ・リスティング画像/動画・Pinterestピンは、すべてこのリポジトリのスクリプトから再生成できます。

- 生成物（PDF / .apkg / MP4 / PNG）はコミットしません（`.gitignore` 参照）。ソースコード＋小さなソースデータのみを保存します。
- 元の作業場所は `~/workspace/goals/5-etsy-pdf/` で、本リポジトリはその読み取り専用コピーです（2026-11-23 作成）。

## ディレクトリ構成

| パス | 内容 |
|---|---|
| `workbook/` | ワークブック生成本体（かな / N5漢字 / N5語彙 / N4漢字）。データ生成 `build_*.py`、組版 `make_*.py`、検証 `verify_*.py` |
| `workbook/kanjivg/` | KanjiVG 書き順SVG 380ファイル（使用文字分のみ抜粋。CC BY-SA 3.0） |
| `workbook/fonts/` | 組版に実際に使うフォント3点（NotoSansJP Regular/Bold、M PLUS Rounded 1c Bold）。**GitHub版ではバイナリ制限のためこの3点は除外されています**（ローカルバックアップには含まれます）。GitHubから復元する場合は、Google Fontsから Noto Sans JP と M PLUS Rounded 1c を取得してこのフォルダに入れてください |
| `workbook/sources/` | 小さなソースデータ（OpenJLPT N5漢字JSON抜粋、語彙CSV N5/N4/N3、103字リスト出典メモ） |
| `decks/` | Ankiデッキ生成（`make_decks.py`）、検証、インポートガイド、デッキ用リスティング画像 |
| `listing-images/` | かなワークブックのリスティング画像生成 |
| `listing-images-kanji/` | N5漢字ワークブックのリスティング画像生成（現行 v5） |
| `listing-images-vocab/` | N5語彙ワークブックのリスティング画像生成 |
| `listing-images-kanji-n4/` | N4漢字ワークブックのリスティング画像生成 |
| `videos/` | リスティング動画生成（`make_listing_video.py`、ffmpeg必須） |
| `pinterest/` | Pinterestピン生成（`make_pins.py` / `make_pins_n4.py` / `make_free_pins.py`）と投稿文（`POSTS.md`） |
| `make_sample_images.py` | ワークブックPDFからサンプルページ画像を切り出す |
| `docs/` | 商品仕様・出品文・検証記録・OSS調査（`OSS-SURVEY.md` / `OSS-SURVEY-2.md`） |
| `GOAL.md` | 事業ゴールメモ |

## セットアップ

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# 動画生成には別途 ffmpeg が必要です（apt install ffmpeg 等）
```

## 実行手順（現行バージョン）

スクリプトは相対パスで互いを参照するため、原則として各ディレクトリに移動して実行してください。

### かなワークブック（現行 v3・102ページ）
```bash
cd workbook
python make_workbook_v3.py        # → japanese-kana-workbook-v3.pdf
python verify_v3.py
python make_free_sample.py        # 無料サンプルPDF
python check_kvg_strokes.py       # KanjiVG画数の照合
```

### N5漢字ワークブック（現行 v5・115ページ）
```bash
cd workbook
python build_kanji_data_v3.py     # → kanji_data_v3.py（要: workbook/sources/ のデータ）
python make_kanji_workbook_v5.py  # → japanese-kanji-n5-workbook-v5.pdf
python verify_kanji_v3.py
```
※ 初期版の `build_kanji_data.py` は OpenJLPT リポジトリを `/tmp/OpenJLPT` にクローンした状態を前提にしています（本リポジトリには含みません。下記「含まれていないもの」参照）。

### N5語彙ワークブック（現行 v4.2・157ページ）
```bash
cd workbook
python build_vocab_v42.py            # → vocab_data_v42.json / quiz_data_v42.json
python make_vocab_workbook_v42.py    # → japanese-vocab-n5-workbook-v4.2.pdf
python verify_vocab_v42.py
```

### N4漢字ワークブック（現行 v3・196ページ）
```bash
cd workbook
python build_kanji_data_n4.py        # → kanji_data_n4.py
python make_kanji_workbook_n4_v3.py  # → japanese-kanji-n4-workbook-v3.pdf
python verify_kanji_n4_v3.py
```

### Ankiデッキ（かな / N5漢字）
```bash
cd decks
python make_decks.py            # → *.apkg（genanki使用、モデル/デッキIDは固定定数）
python verify_decks.py          # .apkg内ノートとソースデータの全数突合
python make_import_guides.py    # インポートガイドPDF
python make_deck_listing_images.py
```

### リスティング画像
```bash
python listing-images/make_listing_images.py
python listing-images-kanji/make_listing_images_kanji_v5.py
python listing-images-vocab/make_listing_images_vocab.py
python listing-images-kanji-n4/make_listing_images_kanji_n4.py
python make_sample_images.py    # サンプルページ画像（要: 生成済みワークブックPDF）
```

### リスティング動画（10秒・無音）
```bash
cd videos
python make_listing_video.py kana      # キー: kana / kanji / kanji_n4 / vocab
```

### Pinterestピン
```bash
cd pinterest
python make_pins.py        # かな / N5漢字 / N5語彙ピン＋動画ピン
python make_pins_n4.py     # N4漢字ピン
python make_free_pins.py   # 無料サンプル用ピン（要: 無料サンプルPDF）
```

## 含まれていないもの（除外したもの）

| 対象 | 理由 | 復元方法 |
|---|---|---|
| 生成済みPDF / .apkg / MP4 / PNG | 生成物。再生成可能 | 上記手順で再生成 |
| `workbook/.venv/`（687MB） | 仮想環境 | `pip install -r requirements.txt` |
| `workbook/sources/jmdict-eng-3.6.2.json`（113MB）、`jmdict-eng-common-3.6.2.json`（16MB） | 大容量の第三者辞書データ | JMdict（EDRDG）公式配布から同バージョン 3.6.2 を再取得 |
| `workbook/sources/kanjidic2.xml`（15MB） | 大容量の第三者辞書データ | EDRDG 公式配布から再取得 |
| OpenJLPT リポジトリ全体 | 作業時に `/tmp/OpenJLPT` へ一時クローンしていたもの | https://github.com/evanclan/OpenJLPT から再クローン（抜粋JSONは `workbook/sources/openjlpt-kanji-n5.json` に保存済み） |
| フォント4点（NotoSansCJKjp Regular/Bold、各16–17MB、NotoSansJP-VF、M PLUS Rounded 1c Regular） | 生成コードから参照されていない未使用フォント | 必要なら Google Fonts から再取得 |
| `__pycache__/` | キャッシュ | — |

## バックアップからの復元手順

1. このリポジトリをクローン（またはZIPを展開）する。
2. 「セットアップ」のとおり venv を作り `pip install -r requirements.txt` を実行する。動画を作る場合は ffmpeg も入れる。
3. 「含まれていないもの」の表に従い、必要な大容量ソースデータ（JMdict / KANJIDIC2）を `workbook/sources/` に戻す（語彙・漢字のデータ再生成時のみ必要。既存の `vocab_data_*.json` / `kanji_data_*.py` から組版だけ行う場合は不要）。
4. 「実行手順」の現行バージョンのスクリプトを実行し、生成物が元のページ数と一致するか `verify_*.py` で確認する。
   - かな v3: 102ページ / N5漢字 v5: 115ページ / N5語彙 v4.2: 157ページ / N4漢字 v3: 196ページ

## ライセンス

自前コード以外の第三者データ・ライブラリのライセンスは `THIRD_PARTY_LICENSES.md` を参照してください。
特に KanjiVG（CC BY-SA 3.0）と OpenJLPT / KANJIDIC2（CC BY-SA 4.0）は、商品PDF内でのクレジット表記が条件です。

# Third-Party Licenses

JapanAtlas 商品生成で利用している第三者データ・ライブラリのライセンス記録です。
出典: ローカルのデータファイル実物、`docs/OSS-SURVEY.md`（2026-11-19/20調査）、`docs/OSS-SURVEY-2.md`（2026-11-22調査）、本番環境の pip メタデータ（2026-11-23確認）。

## データ

### KanjiVG
- URL: https://github.com/KanjiVG/kanjivg
- 用途: 書き順図SVG（`workbook/kanjivg/` に使用文字380ファイルを抜粋収録）
- ライセンス: **CC BY-SA 3.0**（確認済み）
  - 根拠: 収録SVG全ファイルのヘッダーに "distributed under the conditions of the Creative Commons Attribution-Share Alike 3.0 Licence"（Copyright (C) 2009/2010/2011 Ulrich Apel）と明記。OSS-SURVEY.md の目視確認とも一致。
  - 条件: クレジット表記必須（商品PDF内に表記済み）。書き順図データそのものを再配布する部分は SA 条件に従う。
- 利用バージョン: **未検証（unverified）** — ローカルに取得時のリリース番号の記録なし。OSS-SURVEY.md 調査時点（2026-11-19/20）の最新データリリースは r20250816 だが、ローカル抜粋がその版と同一かは確認できていない。

### OpenJLPT
- URL: https://github.com/evanclan/OpenJLPT
- 用途: JLPT N5 漢字リスト・読み・意味・例語、語彙データの源流（`workbook/sources/openjlpt-kanji-n5.json` 抜粋、`workbook/sources/vocab-*.csv` の源流）
- ライセンス: **CC BY-SA 4.0**（確認済み）
  - 根拠: OSS-SURVEY.md の目視確認、および生成コード内クレジット（`build_kanji_data.py`: "OpenJLPT (CC BY-SA 4.0)"、生成PDFのクレジット表記）。
  - 注意: JLPTレベル付けは公式リストではなく Jonathan Waller（tanos.co.uk、CC BY）のコミュニティリストが源流。商品説明では「目安」として扱う。
- 利用バージョン: **未検証（unverified）** — OpenJLPT は上流から月次で再構築されるプロジェクトで、当方ではバージョンを固定（ピン留め）していない。作業時は `/tmp/OpenJLPT` への一時クローンから取得した。

### KANJIDIC2 / JMdict（EDRDG）
- URL: https://www.edrdg.org/ （配布元）
- 用途: 漢字の読み・画数・頻度（KANJIDIC2）、語の意味・読み（JMdict）。データファイル自体は大容量のため本リポジトリには含めず、ファイル名に含まれる版のみ記録する。
- ライセンス:
  - KANJIDIC2: **CC BY-SA 4.0**（OSS-SURVEY.md 確認済み）
  - JMdict: **EDRDG ライセンス**（帰属表示等の条件付きで商用可。OSS-SURVEY.md 記載）
- 利用バージョン: JMdict **3.6.2**（ローカルファイル名 `jmdict-eng-3.6.2.json` / `jmdict-eng-common-3.6.2.json` より確認）。KANJIDIC2 の版は **未検証**（ファイル名・内部に版記録なし）。

## ライブラリ

### genanki
- URL: https://github.com/kerrickstaley/genanki
- 用途: Anki デッキ（.apkg）生成（`decks/make_decks.py`）
- ライセンス: **MIT**（確認済み）
  - 根拠: 本番環境の pip メタデータ（`pip show genanki` → License: MIT）、および OSS-SURVEY-2.md の目視確認（リポジトリルートに `LICENSE.txt` 実在、GitHub判定 MIT）。
- 利用バージョン: **0.13.1**（pip メタデータで確認済み。requirements.txt にピン留め）

### その他の主要ライブラリ（pip、requirements.txt に版を固定）
| ライブラリ | バージョン | ライセンス（一般情報・本調査では一次確認未実施） |
|---|---|---|
| reportlab | 5.1.0 | BSD（ReportLabライセンス）※未検証 |
| pillow | 13.0.0 | MIT-CMU（HPND系）※未検証 |
| pymupdf | 2.1 | AGPL-3.0 / 商用デュアル ※未検証 — Webサービス化する場合は要確認（生成PDF自体は対象外という整理は OSS-SURVEY.md 参照） |
| svgpathtools | 1.8.0 | MIT ※未検証 |
| SudachiPy / sudachidict-core | 0.7.0 / 20261015 | Apache-2.0 ※未検証（辞書のライセンスは別途確認が必要と OSS-SURVEY.md に記載） |

※未検証のものは、配布形態が変わる（ツール配布・サービス化）タイミングで一次情報を確認すること。本リポジトリの用途（自社内での生成と生成物の販売）については OSS-SURVEY.md / OSS-SURVEY-2.md の整理に従う。

## フォント（`workbook/fonts/` に収録したもの）
| フォント | ライセンス |
|---|---|
| Noto Sans JP (Regular / Bold) | SIL Open Font License 1.1（Google Fonts 配布）※フォントファイル自体にライセンス文は同梱されていないため、厳密には未検証 |
| M PLUS Rounded 1c Bold | SIL Open Font License 1.1（Google Fonts 配布）※同上 |

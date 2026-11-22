#!/usr/bin/env python3
"""Generate Anki .apkg decks for JapanAtlas (Etsy) from verified workbook data.

Decks:
  (a) japanese-kana-flashcards.apkg      - all 92 kana (46 hiragana + 46 katakana)
      front: the character
      back:  reading (kana), romaji, stroke count, example word
      Data: workbook/make_workbook_v1.py HIRAGANA / KATAKANA tables
            (the verified data behind the kana workbook v3; stroke counts
            cross-checked against KanjiVG at workbook build time).
  (b) japanese-kanji-n5-flashcards.apkg  - 103 JLPT N5 (former Level 4) kanji
      front: the kanji
      back:  on'yomi, kun'yomi, meanings, stroke count, two example words
      Data: workbook/kanji_data_v3.py KANJI
            (KANJIDIC2 / EDRDG, CC BY-SA 4.0; verified in VERIFY-KANJI-V3).

Library: genanki (MIT) - https://github.com/kerrickstaley/genanki
Model/deck IDs are fixed constants so regenerated decks update in place
instead of duplicating note types / decks in a buyer's Anki collection.
Note GUIDs are derived from the character, so content fixes update the
existing notes on re-import.

No new learning data is created here; every field comes from the verified
workbook data files above.
"""
import html
import os
import sys

import genanki

BASE = os.path.dirname(os.path.abspath(__file__))
WORKBOOK = os.path.join(BASE, "..", "workbook")
sys.path.insert(0, os.path.abspath(WORKBOOK))

import make_workbook_v1 as kana_data  # noqa: E402
import kanji_data_v3  # noqa: E402

OUT_DIR = BASE

CSS = """
.card {
  font-family: "Noto Sans JP", "Hiragino Sans", "Yu Gothic", sans-serif;
  text-align: center;
  color: #222222;
  background-color: #ffffff;
}
.big { font-size: 96px; font-weight: bold; color: #1F3A5F; }
.script { font-size: 18px; color: #5A6E87; letter-spacing: 2px; }
.reading { font-size: 40px; font-weight: bold; }
.romaji { font-size: 28px; color: #2E7D6B; }
.meta { font-size: 20px; color: #444444; margin-top: 10px; }
.example { font-size: 24px; margin-top: 14px; }
.example .word { font-weight: bold; }
.footer { font-size: 13px; color: #9DB2C8; margin-top: 28px; }
"""

# ---------------------------------------------------------------- kana deck
KANA_MODEL_ID = 1607392401
KANA_DECK_ID = 2059400110

kana_model = genanki.Model(
    KANA_MODEL_ID,
    "JapanAtlas Kana",
    fields=[
        {"name": "Character"},
        {"name": "Script"},
        {"name": "Reading"},
        {"name": "Romaji"},
        {"name": "Strokes"},
        {"name": "ExampleWord"},
        {"name": "ExampleRomaji"},
        {"name": "ExampleMeaning"},
        {"name": "Note"},
    ],
    templates=[
        {
            "name": "Kana Recognition",
            "qfmt": '<div class="script">{{Script}}</div>'
                    '<div class="big">{{Character}}</div>',
            "afmt": "{{FrontSide}}<hr id=\"answer\">"
                    '<div class="reading">{{Reading}}</div>'
                    '<div class="romaji">{{Romaji}}</div>'
                    '<div class="meta">Strokes: {{Strokes}}</div>'
                    '<div class="example">Example: '
                    '<span class="word">{{ExampleWord}}</span> '
                    '({{ExampleRomaji}}) - {{ExampleMeaning}}</div>'
                    '<div class="meta">{{Note}}</div>'
                    '<div class="footer">JapanAtlas - Hiragana &amp; Katakana Workbook</div>',
        },
    ],
    css=CSS,
)


class KanaNote(genanki.Note):
    @property
    def guid(self):
        return genanki.guid_for("japanatlas-kana", self.fields[1], self.fields[0])


def build_kana_deck():
    deck = genanki.Deck(KANA_DECK_ID, "JapanAtlas::Hiragana & Katakana (92)")
    deck.description = (
        "All 46 hiragana and 46 katakana: reading, romaji, stroke count and "
        "an example word for every character. Companion deck to the "
        "JapanAtlas Hiragana & Katakana Workbook. Kana stroke-order data: "
        "KanjiVG (CC BY-SA 3.0)."
    )
    count = 0
    for script, table in (("Hiragana", kana_data.HIRAGANA),
                          ("Katakana", kana_data.KATAKANA)):
        for kana, romaji, strokes, word, word_romaji, word_en, note in table:
            fields = [
                html.escape(kana),
                script,
                html.escape(kana),
                html.escape(romaji),
                str(strokes),
                html.escape(word),
                html.escape(word_romaji),
                html.escape(word_en),
                html.escape(note) if note else "",
            ]
            deck.add_note(KanaNote(
                model=kana_model, fields=fields,
                tags=["japanatlas", "kana", script.lower()]))
            count += 1
    out = os.path.join(OUT_DIR, "japanese-kana-flashcards.apkg")
    genanki.Package(deck).write_to_file(out)
    return out, count


# ---------------------------------------------------------------- kanji deck
KANJI_MODEL_ID = 1607392402
KANJI_DECK_ID = 2059400111

kanji_model = genanki.Model(
    KANJI_MODEL_ID,
    "JapanAtlas Kanji N5",
    fields=[
        {"name": "Kanji"},
        {"name": "Onyomi"},
        {"name": "Kunyomi"},
        {"name": "Meanings"},
        {"name": "Strokes"},
        {"name": "Example1"},
        {"name": "Example2"},
    ],
    templates=[
        {
            "name": "Kanji Recognition",
            "qfmt": '<div class="script">JLPT N5 KANJI</div>'
                    '<div class="big">{{Kanji}}</div>',
            "afmt": "{{FrontSide}}<hr id=\"answer\">"
                    '<div class="meta">On: <b>{{Onyomi}}</b></div>'
                    '<div class="meta">Kun: <b>{{Kunyomi}}</b></div>'
                    '<div class="reading" style="font-size:30px">{{Meanings}}</div>'
                    '<div class="meta">Strokes: {{Strokes}}</div>'
                    '<div class="example">{{Example1}}</div>'
                    '<div class="example">{{Example2}}</div>'
                    '<div class="footer">JapanAtlas - JLPT N5 Kanji Workbook (103)</div>',
        },
    ],
    css=CSS,
)


class KanjiNote(genanki.Note):
    @property
    def guid(self):
        return genanki.guid_for("japanatlas-kanji-n5", self.fields[0])


def _example_html(ex):
    word, reading, romaji, meaning = ex
    return (f'<span class="word">{html.escape(word)}</span> '
            f'({html.escape(reading)} / {html.escape(romaji)}) - '
            f'{html.escape(meaning)}')


def build_kanji_deck():
    deck = genanki.Deck(KANJI_DECK_ID, "JapanAtlas::JLPT N5 Kanji (103)")
    deck.description = (
        "The 103 kanji of the former JLPT Level 4 set (the community-standard "
        "N5 list): on'yomi, kun'yomi, meanings, stroke count and two example "
        "words per kanji. Companion deck to the JapanAtlas JLPT N5 Kanji "
        "Workbook. Kanji data: KANJIDIC2 / EDRDG (CC BY-SA 4.0); JLPT levels "
        "follow the community lists (Jonathan Waller / tanos.co.uk, CC BY) - "
        "the JLPT has published no official list since 2010."
    )
    count = 0
    for entry in kanji_data_v3.KANJI:
        examples = entry["examples"]
        ex1 = _example_html(examples[0]) if len(examples) > 0 else ""
        ex2 = _example_html(examples[1]) if len(examples) > 1 else ""
        fields = [
            html.escape(entry["char"]),
            html.escape("、".join(entry["on"])),
            html.escape("、".join(entry["kun"])),
            html.escape(", ".join(entry["meanings"])),
            str(entry["strokes"]),
            ex1,
            ex2,
        ]
        deck.add_note(KanjiNote(
            model=kanji_model, fields=fields,
            tags=["japanatlas", "kanji", "jlpt-n5"]))
        count += 1
    out = os.path.join(OUT_DIR, "japanese-kanji-n5-flashcards.apkg")
    genanki.Package(deck).write_to_file(out)
    return out, count


if __name__ == "__main__":
    for builder in (build_kana_deck, build_kanji_deck):
        path, n = builder()
        print(f"{os.path.basename(path)}: {n} notes -> {path}")

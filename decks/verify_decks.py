#!/usr/bin/env python3
"""Verify the generated .apkg decks by reading them back as SQLite.

An .apkg is a zip containing collection.anki2 (SQLite). We open it with the
standard library only and check:
  - note count and card count match the verified source data (92 / 103)
  - every source character is present exactly once as a note's first field
  - spot-check full field contents of sample notes against the source data
  - the deck name stored in the collection matches the expected deck name
"""
import json
import os
import sqlite3
import sys
import tempfile
import zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
WORKBOOK = os.path.join(BASE, "..", "workbook")
sys.path.insert(0, os.path.abspath(WORKBOOK))

import make_workbook_v1 as kana_data  # noqa: E402
import kanji_data_v3  # noqa: E402

FS = "\x1f"  # Anki field separator


def read_apkg(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        assert "collection.anki2" in names, f"no collection.anki2 in {names}"
        raw = z.read("collection.anki2")
    with tempfile.NamedTemporaryFile(suffix=".anki2", delete=False) as f:
        f.write(raw)
        tmp = f.name
    con = sqlite3.connect(tmp)
    notes = con.execute("SELECT guid, flds, tags FROM notes ORDER BY rowid").fetchall()
    cards = con.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
    col = con.execute("SELECT decks FROM col").fetchone()[0]
    con.close()
    os.unlink(tmp)
    deck_names = [d["name"] for d in json.loads(col).values()]
    return notes, cards, deck_names


def check_kana():
    path = os.path.join(BASE, "japanese-kana-flashcards.apkg")
    notes, cards, deck_names = read_apkg(path)
    expected = {}
    for script, table in (("Hiragana", kana_data.HIRAGANA),
                          ("Katakana", kana_data.KATAKANA)):
        for row in table:
            expected[(script, row[0])] = row
    assert len(notes) == 92, f"kana notes: {len(notes)} != 92"
    assert cards == 92, f"kana cards: {cards} != 92"
    assert any("Hiragana & Katakana" in n for n in deck_names), deck_names
    seen = set()
    for guid, flds, tags in notes:
        f = flds.split(FS)
        # Character, Script, Reading, Romaji, Strokes, ExampleWord,
        # ExampleRomaji, ExampleMeaning, Note
        assert len(f) == 9, f"kana field count {len(f)}"
        key = (f[1], f[0])
        assert key in expected, f"unexpected kana note {key}"
        assert key not in seen, f"duplicate kana note {key}"
        seen.add(key)
        kana, romaji, strokes, word, word_romaji, word_en, note = expected[key]
        assert f[2] == kana and f[3] == romaji and f[4] == str(strokes), f
        assert f[5] == word and f[6] == word_romaji and f[7] == word_en, f
        assert f[8] == (note or ""), f
    assert seen == set(expected), "kana coverage mismatch"
    print(f"KANA DECK OK: 92 notes / 92 cards, all fields match source data")
    for guid, flds, tags in notes[:1] + notes[46:47]:
        print("  sample:", " | ".join(flds.split(FS)[:8]))


def check_kanji():
    path = os.path.join(BASE, "japanese-kanji-n5-flashcards.apkg")
    notes, cards, deck_names = read_apkg(path)
    expected = {e["char"]: e for e in kanji_data_v3.KANJI}
    assert len(notes) == 103, f"kanji notes: {len(notes)} != 103"
    assert cards == 103, f"kanji cards: {cards} != 103"
    assert any("JLPT N5 Kanji" in n for n in deck_names), deck_names
    seen = set()
    for guid, flds, tags in notes:
        f = flds.split(FS)
        # Kanji, Onyomi, Kunyomi, Meanings, Strokes, Example1, Example2
        assert len(f) == 7, f"kanji field count {len(f)}"
        char = f[0]
        assert char in expected and char not in seen, char
        seen.add(char)
        e = expected[char]
        assert f[1] == "、".join(e["on"]), f
        assert f[2] == "、".join(e["kun"]), f
        assert f[3] == ", ".join(e["meanings"]), f
        assert f[4] == str(e["strokes"]), f
        for i, ex in enumerate(e["examples"][:2]):
            assert ex[0] in f[5 + i] and ex[3] in f[5 + i], f
    assert seen == set(expected), "kanji coverage mismatch"
    print(f"KANJI DECK OK: 103 notes / 103 cards, all fields match source data")
    for guid, flds, tags in notes[:2]:
        print("  sample:", " | ".join(flds.split(FS)[:5]))


if __name__ == "__main__":
    check_kana()
    check_kanji()
    print("VERIFY PASSED")

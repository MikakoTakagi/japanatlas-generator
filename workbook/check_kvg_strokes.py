#!/usr/bin/env python3
"""Check KanjiVG stroke counts for all 92 kana against the v1 verified data.

Imports HIRAGANA / KATAKANA tables from make_workbook_v1.py and counts the
paths in each KanjiVG SVG (kanjivg/<codepoint>.svg) using the same loader
logic as make_stroke_order_sample.py. Prints OK / MISMATCH per character.
"""
import importlib.util
import os
import re
import xml.etree.ElementTree as ET

BASE = os.path.dirname(os.path.abspath(__file__))
SVG_NS = "{http://www.w3.org/2000/svg}"

spec = importlib.util.spec_from_file_location("wb1", os.path.join(BASE, "make_workbook_v1.py"))
wb1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wb1)


def kvg_count(ch):
    stem = format(ord(ch), "05x")
    path = os.path.join(BASE, "kanjivg", stem + ".svg")
    if not os.path.exists(path):
        return None, None, stem
    root = ET.parse(path).getroot()
    group = None
    ngroup = None
    for g in root.iter(SVG_NS + "g"):
        gid = g.get("id", "")
        if gid.startswith("kvg:StrokePaths"):
            group = g
        elif gid.startswith("kvg:StrokeNumbers"):
            ngroup = g
    if group is None:
        return None, None, stem
    n_paths = len([p for p in group.iter(SVG_NS + "path")])
    n_nums = len([t for t in ngroup.iter(SVG_NS + "text")]) if ngroup is not None else 0
    return n_paths, n_nums, stem


def main():
    total = ok = 0
    problems = []
    for name, table in (("HIRAGANA", wb1.HIRAGANA), ("KATAKANA", wb1.KATAKANA)):
        for row in table:
            ch, romaji, v1_strokes = row[0], row[1], row[2]
            total += 1
            n, nnum, stem = kvg_count(ch)
            if n is None:
                problems.append(f"{name} {ch} ({romaji}) [{stem}]: SVG missing or no StrokePaths")
                print(f"MISSING  {ch} {romaji:6s} v1={v1_strokes} svg=? file={stem}.svg")
            elif n != v1_strokes:
                problems.append(f"{name} {ch} ({romaji}) [{stem}]: v1={v1_strokes} svg={n}")
                print(f"MISMATCH {ch} {romaji:6s} v1={v1_strokes} svg={n} numbers={nnum}")
            elif nnum != n:
                problems.append(f"{name} {ch} ({romaji}) [{stem}]: stroke numbers {nnum} != strokes {n}")
                print(f"NUMDIFF  {ch} {romaji:6s} v1={v1_strokes} svg={n} numbers={nnum}")
            else:
                ok += 1
                print(f"OK       {ch} {romaji:6s} strokes={n}")
    print(f"\n{ok}/{total} characters match (strokes and number labels).")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print(" -", p)


if __name__ == "__main__":
    main()

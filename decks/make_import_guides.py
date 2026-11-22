#!/usr/bin/env python3
"""Build the import-guide PDFs bundled with the JapanAtlas Anki decks.
US Letter, 2 pages, English. Uses the workbook Noto Sans JP fonts."""
import pymupdf

WB = "/home/hatch/workspace/goals/5-etsy-pdf/workbook"
OUT = "/home/hatch/workspace/goals/5-etsy-pdf/decks"
FB = f"{WB}/fonts/NotoSansJP-Bold.ttf"
FR = f"{WB}/fonts/NotoSansJP-Regular.ttf"

NAVY = (30 / 255, 58 / 255, 86 / 255)
TEAL = (46 / 255, 125 / 255, 107 / 255)
ORANGE = (245 / 255, 166 / 255, 35 / 255)
INK = (38 / 255, 50 / 255, 66 / 255)
GRAY = (90 / 255, 110 / 255, 135 / 255)

PW, PH = 612, 792  # US Letter


def build(fname, title, deck_file, deck_name, card_line, credits):
    doc = pymupdf.open()
    fonts = {"bold": FB, "reg": FR}

    def new_page(first=False):
        page = doc.new_page(width=PW, height=PH)
        page.insert_font(fontname="B", fontfile=FB)
        page.insert_font(fontname="R", fontfile=FR)
        # top band
        page.draw_rect(pymupdf.Rect(0, 0, PW, 10), color=TEAL, fill=TEAL)
        page.draw_rect(pymupdf.Rect(0, PH - 10, PW, PH), color=ORANGE, fill=ORANGE)
        if first:
            page.draw_rect(pymupdf.Rect(0, 10, PW, 118), color=NAVY, fill=NAVY)
            page.insert_text((48, 58), "JapanAtlas", fontsize=15, fontname="B", color=(1, 1, 1))
            page.insert_text((48, 96), title, fontsize=20, fontname="B", color=(1, 1, 1))
            return page, 150
        return page, 64

    def heading(page, y, text):
        page.insert_text((48, y), text, fontsize=14.5, fontname="B", color=NAVY)
        page.draw_line(pymupdf.Point(48, y + 7), pymupdf.Point(150, y + 7),
                       color=ORANGE, width=2.2)
        return y + 28

    def body(page, y, text, size=11, lh=16, color=INK, fontname="R", x=48, w=PW - 96):
        rect = pymupdf.Rect(x, y - size, x + w, PH - 60)
        rc = page.insert_textbox(rect, text, fontsize=size, fontname=fontname,
                                 color=color, lineheight=lh / size)
        assert rc >= 0, f"text overflow in guide (rc={rc})"
        # measure the true bottom of the rendered text on this page
        max_y = 0
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    max_y = max(max_y, span["bbox"][3])
        return max_y + 30

    # ---------------- page 1
    page, y = new_page(first=True)
    y = heading(page, y, "What you received")
    y = body(page, y,
             f"• {deck_file} - the Anki deck file ({card_line})\n"
             f"• import-guide PDF (this file) - how to import the deck and study with it\n"
             "Nothing else is needed. Anki itself is a separate free app (see Step 1).")
    y += 14
    y = heading(page, y, "Step 1 - Get the Anki app (free)")
    y = body(page, y,
             "• Computer (Windows / Mac / Linux): download Anki free from apps.ankiweb.net\n"
             "• Android: install AnkiDroid free from Google Play\n"
             "• iPhone / iPad: install AnkiMobile from the App Store (a paid app made by the Anki team)\n"
             "• Optional: create a free AnkiWeb account (ankiweb.net) to sync your progress between devices.")
    y += 14
    y = heading(page, y, "Step 2 - Import the deck")
    y = body(page, y,
             "On a computer:\n"
             "1. Download the .apkg file from your Etsy purchase (Your account > Purchases and reviews).\n"
             "2. Double-click the .apkg file - Anki opens and imports it. (Or in Anki: File > Import and pick the file.)\n"
             f"3. The deck appears in Anki's deck list as \"{deck_name}\".\n\n"
             "On Android (AnkiDroid):\n"
             "1. Download the .apkg file to your phone.\n"
             "2. Tap the file in your Downloads / Files app and choose AnkiDroid - or open AnkiDroid, tap the menu, and use Import.\n\n"
             "On iPhone / iPad (AnkiMobile):\n"
             "1. Save the .apkg file to Files, or send it to yourself by email / AirDrop from a computer.\n"
             "2. Open the file and share / open it in AnkiMobile to import.")
    page.insert_text((48, PH - 34), "JapanAtlas - Japanese learning workbooks & decks on Etsy",
                     fontsize=9, fontname="R", color=GRAY)

    # ---------------- page 2
    page, y = new_page()
    y = heading(page, y, "Step 3 - Study a little every day")
    y = body(page, y,
             "Tap the deck name and choose Study Now. For each card:\n"
             "1. Look at the front and say the reading (and meaning) out loud before you flip the card.\n"
             "2. Tap Show Answer, then honestly tap Again, Hard, Good or Easy.\n"
             "3. Anki schedules the next review for each card - cards you know come back later, cards you miss come back sooner. This is spaced repetition, and it is why Anki works so well.\n\n"
             "Tips:\n"
             "• Finish your reviews every day - they only take a few minutes, and skipping days makes them pile up.\n"
             "• The default pace (20 new cards a day) is plenty. Lower it in the deck options if it feels like too much.\n"
             "• Say it out loud, and write the character on paper while you review - writing builds a second memory.")
    y += 14
    y = heading(page, y, "Pairs with the workbook")
    y = body(page, y,
             "This deck uses the same characters, readings and example words as the matching JapanAtlas workbook. "
             "Write each character in the workbook first - with its stroke-order diagrams and tracing rows - then keep it "
             "in memory with this deck. Find the workbooks in our Etsy shop: JapanAtlas.")
    y += 14
    y = heading(page, y, "Credits & data sources")
    y = body(page, y, credits, size=10, lh=14.5)
    y += 10
    y = heading(page, y, "Need help?")
    y = body(page, y,
             "If the file will not import, or anything looks wrong, send us a message through Etsy and we will make it right. "
             "For personal and classroom use only - please do not share, resell or redistribute the files.\n\n"
             "Happy studying!")

    doc.subset_fonts()
    doc.save(f"{OUT}/{fname}", garbage=4, deflate=True)
    print(fname, doc.page_count, "pages")


build(
    "import-guide-kana.pdf",
    "Hiragana & Katakana Anki Deck - Import Guide",
    "japanese-kana-flashcards.apkg",
    "JapanAtlas::Hiragana & Katakana (92)",
    "92 cards: all 46 hiragana + 46 katakana, each with reading, romaji, stroke count and an example word",
    "Kana stroke-order data: KanjiVG (https://kanjivg.tagaini.net), CC BY-SA 3.0. "
    "Card data was compiled from the same verified data set as the JapanAtlas Hiragana & Katakana Workbook.",
)

build(
    "import-guide-kanji.pdf",
    "JLPT N5 Kanji Anki Deck - Import Guide",
    "japanese-kanji-n5-flashcards.apkg",
    "JapanAtlas::JLPT N5 Kanji (103)",
    "103 cards: the classic JLPT N5 kanji set, each with ON and KUN readings, meanings, stroke count and two example words",
    "Kanji data: KANJIDIC2 / JMdict, The Electronic Dictionary Research and Development Group (EDRDG, "
    "https://www.edrdg.org/), CC BY-SA 4.0. JLPT levels follow the community lists by Jonathan Waller "
    "(tanos.co.uk), CC BY - the JLPT has published no official kanji list since 2010. Kanji stroke-order data: "
    "KanjiVG (https://kanjivg.tagaini.net), CC BY-SA 3.0. Card data was compiled from the same verified data set "
    "as the JapanAtlas JLPT N5 Kanji Workbook.",
)

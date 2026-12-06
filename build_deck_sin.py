#!/usr/bin/env python
"""Build a separate Anki deck (.apkg) for the words ilo sitelen draws that the
120-word deck from build_deck.py leaves out.

Glyphs are rendered from the nasin nanpa font embedded in ilo-sitelen/index.html,
by UCSUR codepoint, so they are the same glyphs the app draws. Everything this
deck adds has its own IDs and file names, so importing it leaves the 120-word
deck, its cards and its review history alone.
"""
import base64
import csv
import io
import re
import tempfile
from pathlib import Path

import genanki
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

# Importing build_deck is safe: its work happens in main(). Same card design.
from build_deck import CSS, GLYPH_SIZE, MODEL as BASE_MODEL, contact_sheet

HERE = Path(__file__).parent
# ilo sitelen's repo, checked out beside this one.
APP = HERE.parent / "ilo-sitelen" / "index.html"
GLYPH_DIR = HERE / "glyphs_sin"
OUT = HERE / "toki_pona_nimi_sin.apkg"

SCALE = 4        # draw large, then shrink for smooth edges
FONT_PX = 118    # the size of the ink on a tile

MODEL = genanki.Model(
    1759860427,
    "Toki Pona (sitelen pona) nimi sin",
    fields=BASE_MODEL.fields,
    templates=BASE_MODEL.templates,
    css=CSS,
    sort_field_index=0,
)


class SinNote(genanki.Note):
    @property
    def guid(self):
        # Stable per word so re-importing this deck updates it instead of duplicating.
        return genanki.guid_for("toki-pona-nimi-sin", self.fields[0])


def load_font(tmp):
    """Write the app's embedded font to an OTF and map glyph names to codepoints."""
    html = APP.read_text(encoding="utf-8")
    data = re.search(r"font/woff2;base64,([A-Za-z0-9+/=]+)", html).group(1)
    font = TTFont(io.BytesIO(base64.b64decode(data)))
    font.flavor = None
    path = Path(tmp) / "nasin-nanpa.otf"
    font.save(path)
    by_name = {name: cp for cp, name in font.getBestCmap().items()}
    return path, by_name


def app_words():
    html = APP.read_text(encoding="utf-8")
    return re.search(r'const WORDS = new Set\(\("([^"]+)"\)', html).group(1).split(" ")


def render_glyph(font, codepoint, word):
    """Black ink on a transparent square, centred, like the 120-word deck's tiles."""
    big = GLYPH_SIZE * SCALE
    mask = Image.new("L", (big * 2, big * 2), 0)
    ImageDraw.Draw(mask).text((big // 2, big // 2), chr(codepoint), font=font, fill=255)
    bbox = mask.getbbox()
    assert bbox, f"no ink for {word}"
    mask = mask.crop(bbox)
    mask = mask.resize((max(1, mask.width // SCALE), max(1, mask.height // SCALE)), Image.LANCZOS)
    assert max(mask.size) <= GLYPH_SIZE, f"{word} too large: {mask.size}"
    ink = Image.new("RGBA", mask.size, (0, 0, 0, 255))
    ink.putalpha(mask)
    canvas = Image.new("RGBA", (GLYPH_SIZE, GLYPH_SIZE), (0, 0, 0, 0))
    canvas.paste(ink, ((GLYPH_SIZE - ink.width) // 2, (GLYPH_SIZE - ink.height) // 2), ink)
    path = GLYPH_DIR / f"sp_{word}.png"
    canvas.save(path)
    return path


def main():
    with open(HERE / "words_sin.tsv", newline="", encoding="utf-8") as f:
        words = list(csv.DictReader(f, delimiter="\t"))
    names = [w["word"] for w in words]

    # The deck must be exactly the app's charted words minus the other two decks'.
    with open(HERE / "words.tsv", newline="", encoding="utf-8") as f:
        base = {w["word"] for w in csv.DictReader(f, delimiter="\t")}
    # ilo sitelen has gained words since; those are the ku lili deck's (build_deck_ku_lili.py).
    with open(HERE / "words_ku_lili.tsv", newline="", encoding="utf-8") as f:
        base |= {w["word"] for w in csv.DictReader(f, delimiter="\t")}
    expected = [w for w in app_words() if w not in base]
    assert sorted(names) == sorted(expected), set(names) ^ set(expected)

    deck = genanki.Deck(1759860428, f"Toki Pona::nimi sin ({len(words)} words)")
    deck.description = (
        "The words ilo sitelen draws beyond the 120-word deck, "
        "with their sitelen pona glyphs. Rare ones are tagged rare."
    )

    GLYPH_DIR.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        font_path, by_name = load_font(tmp)
        font = ImageFont.truetype(str(font_path), FONT_PX * SCALE)
        paths = [render_glyph(font, by_name[f"{n}Tok"], n) for n in names]
    contact_sheet(paths, HERE / "glyphs_sin_contact_sheet.png")

    for w, p in zip(words, paths):
        deck.add_note(SinNote(
            model=MODEL,
            fields=[w["word"], w["gloss"], w["definition"], f'<img src="{p.name}">'],
            tags=["toki_pona", "nimi_sin"] + (w["tags"] or "").split(),
        ))

    pkg = genanki.Package(deck)
    pkg.media_files = [str(p) for p in paths]
    pkg.write_to_file(OUT)
    print(f"wrote {OUT} with {len(words)} notes ({len(words) * 3} cards)")


if __name__ == "__main__":
    main()

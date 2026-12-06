#!/usr/bin/env python
"""Build a third Anki deck (.apkg): the ku lili and community words, the 40 words
ilo sitelen and sitelen mi know that the 120-word deck (build_deck.py) and the
nimi sin deck (build_deck_sin.py) leave out.

words_ku_lili.tsv: the gloss is ilo sitelen's, the definition is lipu Linku's
English one (api.linku.la, fetched 2026-12-06), and the tags are the word's set
(ku_lili or community) and Linku's usage category (uncommon, obscure, sandbox).

Glyphs are rendered from the nasin nanpa font embedded in ilo-sitelen/index.html,
by glyph name. Everything this deck adds has its own IDs and file names, so
importing it leaves the other two decks, their cards and review history alone.
"""
import base64
import csv
import io
import re
import tempfile
from pathlib import Path

import genanki
from fontTools.ttLib import TTFont
from PIL import ImageFont

# Importing these is safe: their work happens in main(). Same card design.
from build_deck import CSS, MODEL as BASE_MODEL, contact_sheet
from build_deck_sin import FONT_PX, SCALE
import build_deck_sin

HERE = Path(__file__).parent
# ilo sitelen's repo, checked out beside this one.
APP = HERE.parent / "ilo-sitelen" / "index.html"
GLYPH_DIR = HERE / "glyphs_ku_lili"
OUT = HERE / "toki_pona_ku_lili.apkg"

MODEL = genanki.Model(
    1759860437,
    "Toki Pona (sitelen pona) ku lili",
    fields=BASE_MODEL.fields,
    templates=BASE_MODEL.templates,
    css=CSS,
    sort_field_index=0,
)


class KuLiliNote(genanki.Note):
    @property
    def guid(self):
        # Stable per word so re-importing this deck updates it instead of duplicating.
        return genanki.guid_for("toki-pona-ku-lili", self.fields[0])


def app_words():
    """Every word ilo sitelen knows: its charted words, then the ones nasin nanpa 5 added."""
    html = APP.read_text(encoding="utf-8")
    charted = re.search(r'const WORDS = new Set\(\("([^"]+)"\)', html).group(1).split(" ")
    newer = re.search(r'const NEWER = new Set\("([^"]+)"', html).group(1).split(" ")
    return charted + newer


def load_font(tmp, names):
    """Write the app's embedded font to an OTF and give each word a codepoint.

    nasin nanpa has a glyph for eliki but no codepoint for it, so a word whose
    glyph is not in the font's character map gets a free private-use codepoint.
    """
    html = APP.read_text(encoding="utf-8")
    data = re.search(r"font/woff2;base64,([A-Za-z0-9+/=]+)", html).group(1)
    font = TTFont(io.BytesIO(base64.b64decode(data)))
    font.flavor = None
    cmap = font.getBestCmap()
    by_name = {name: cp for cp, name in cmap.items()}
    glyphs = set(font.getGlyphOrder())
    free = 0x10FF00
    for n in names:
        glyph = f"{n}Tok"
        if glyph in by_name:
            continue
        assert glyph in glyphs, f"the font has no glyph for {n}"
        while free in cmap:
            free += 1
        for table in font["cmap"].tables:
            if table.format == 12:  # the tables that reach beyond U+FFFF
                table.cmap[free] = glyph
        by_name[glyph] = free
        free += 1
    path = Path(tmp) / "nasin-nanpa.otf"
    font.save(path)
    return path, by_name


def main():
    with open(HERE / "words_ku_lili.tsv", newline="", encoding="utf-8") as f:
        words = list(csv.DictReader(f, delimiter="\t"))
    names = [w["word"] for w in words]

    # The deck must be exactly the app's words minus the other two decks'.
    have = set()
    for tsv in ("words.tsv", "words_sin.tsv"):
        with open(HERE / tsv, newline="", encoding="utf-8") as f:
            have |= {w["word"] for w in csv.DictReader(f, delimiter="\t")}
    expected = [w for w in app_words() if w not in have]
    assert sorted(names) == sorted(expected), set(names) ^ set(expected)

    deck = genanki.Deck(1759860438, f"Toki Pona::ku lili and community words ({len(words)} words)")
    deck.description = (
        "The ku lili words and the community words that the 120-word deck and the nimi sin deck "
        "leave out, with their sitelen pona glyphs. Definitions from lipu Linku. "
        "Tagged ku_lili or community, and uncommon, obscure or sandbox by Linku's usage category."
    )

    GLYPH_DIR.mkdir(exist_ok=True)
    build_deck_sin.GLYPH_DIR = GLYPH_DIR  # render_glyph saves there
    with tempfile.TemporaryDirectory() as tmp:
        font_path, by_name = load_font(tmp, names)
        font = ImageFont.truetype(str(font_path), FONT_PX * SCALE)
        paths = [build_deck_sin.render_glyph(font, by_name[f"{n}Tok"], n) for n in names]
    contact_sheet(paths, HERE / "glyphs_ku_lili_contact_sheet.png")

    for w, p in zip(words, paths):
        deck.add_note(KuLiliNote(
            model=MODEL,
            fields=[w["word"], w["gloss"], w["definition"], f'<img src="{p.name}">'],
            tags=["toki_pona"] + w["tags"].split(),
        ))

    pkg = genanki.Package(deck)
    pkg.media_files = [str(p) for p in paths]
    pkg.write_to_file(OUT)
    print(f"wrote {OUT} with {len(words)} notes ({len(words) * 3} cards)")


if __name__ == "__main__":
    main()

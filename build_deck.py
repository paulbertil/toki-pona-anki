#!/usr/bin/env python
"""Build an Anki deck (.apkg) for Toki Pona vocabulary with sitelen pona glyphs.

Pairs each of the 120 pu words with its glyph, a short gloss and a fuller
definition from words.tsv. Glyphs are rendered from the nasin nanpa font
embedded in ilo-sitelen/index.html, as in the other two decks.
"""
import csv
import tempfile
from pathlib import Path

import genanki
from PIL import Image, ImageFont

HERE = Path(__file__).parent
GLYPH_DIR = HERE / "glyphs"
OUT = HERE / "toki_pona_sitelen_pona.apkg"

GLYPH_SIZE = 180  # output tile size (square, transparent)


def render_glyphs(words):
    """One tile per word, drawn from the font by glyph name."""
    # Imported here: build_deck_sin imports this file for the card design.
    import build_deck_sin as sin
    sin.GLYPH_DIR = GLYPH_DIR  # render_glyph saves there
    GLYPH_DIR.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        font_path, by_name = sin.load_font(tmp)
        font = ImageFont.truetype(str(font_path), sin.FONT_PX * sin.SCALE)
        return [sin.render_glyph(font, by_name[f"{w['word']}Tok"], w["word"]) for w in words]


def contact_sheet(paths, out):
    """Grid of all glyph tiles (on white), to look them over."""
    cols, size = 12, GLYPH_SIZE
    rows = -(-len(paths) // cols)
    sheet = Image.new("RGB", (cols * size, rows * size), "white")
    for i, p in enumerate(paths):
        g = Image.open(p)
        sheet.paste(g, ((i % cols) * size, (i // cols) * size), g)
    sheet.save(out)


CSS = """
.card { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 22px;
        text-align: center; color: #222; background: #fff; padding: 20px; }
.word { font-size: 48px; font-weight: 600; letter-spacing: 0.02em; }
.gloss { font-size: 30px; margin-top: 10px; }
.def { font-size: 18px; color: #555; margin-top: 18px; line-height: 1.4; max-width: 34em;
       margin-left: auto; margin-right: auto; }
.glyph img { width: 160px; height: 160px; }
.hint { font-size: 14px; color: #999; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.1em; }
hr { border: 0; border-top: 1px solid #ddd; margin: 18px 0; }
.nightMode .card, .night_mode .card { color: #eee; background: #1e1e1e; }
.nightMode .def, .night_mode .def { color: #aaa; }
.nightMode .glyph img, .night_mode .glyph img { filter: invert(1); }
"""

MODEL = genanki.Model(
    1759860417,
    "Toki Pona (sitelen pona)",
    fields=[{"name": "Word"}, {"name": "Gloss"}, {"name": "Definition"}, {"name": "Glyph"}],
    templates=[
        {
            "name": "Word → Meaning",
            "qfmt": '<div class="hint">toki pona</div><div class="word">{{Word}}</div>',
            "afmt": '{{FrontSide}}<hr id="answer"><div class="glyph">{{Glyph}}</div>'
                    '<div class="gloss">{{Gloss}}</div><div class="def">{{Definition}}</div>',
        },
        {
            "name": "Glyph → Word",
            "qfmt": '<div class="hint">sitelen pona</div><div class="glyph">{{Glyph}}</div>',
            "afmt": '{{FrontSide}}<hr id="answer"><div class="word">{{Word}}</div>'
                    '<div class="gloss">{{Gloss}}</div><div class="def">{{Definition}}</div>',
        },
        {
            "name": "Meaning → Word",
            "qfmt": '<div class="hint">english</div><div class="gloss">{{Gloss}}</div>',
            "afmt": '{{FrontSide}}<hr id="answer"><div class="word">{{Word}}</div>'
                    '<div class="glyph">{{Glyph}}</div><div class="def">{{Definition}}</div>',
        },
    ],
    css=CSS,
    sort_field_index=0,
)

DECK = genanki.Deck(1759860418, "Toki Pona::nimi ale (120 words)")
DECK.description = "All 120 pu words of Toki Pona with their sitelen pona glyphs, short glosses and dictionary definitions."


class TokiNote(genanki.Note):
    @property
    def guid(self):
        # Stable per word so re-importing updates instead of duplicating.
        return genanki.guid_for("toki-pona", self.fields[0])


def main():
    with open(HERE / "words.tsv", newline="", encoding="utf-8") as f:
        words = list(csv.DictReader(f, delimiter="\t"))
    assert len(words) == 120, len(words)

    paths = render_glyphs(words)
    contact_sheet(paths, HERE / "glyphs_contact_sheet.png")

    for w, p in zip(words, paths):
        tags = ["toki_pona"] + w["tags"].split()
        DECK.add_note(TokiNote(
            model=MODEL,
            fields=[w["word"], w["gloss"], w["definition"], f'<img src="{p.name}">'],
            tags=tags,
        ))

    pkg = genanki.Package(DECK)
    pkg.media_files = [str(p) for p in paths]
    pkg.write_to_file(OUT)
    print(f"wrote {OUT} with {len(words)} notes ({len(words) * 3} cards)")


if __name__ == "__main__":
    main()

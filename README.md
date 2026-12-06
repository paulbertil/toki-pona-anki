# toki pona Anki decks

Three Anki decks for learning toki pona words together with their sitelen pona glyphs. Between them they cover the
181 words that [ilo sitelen](https://ilositelen.app) and sitelen mi know.

| Deck file | Words | What is in it |
|---|---|---|
| `toki_pona_sitelen_pona.apkg` | 120 | pu: the words of Sonja Lang's first book, Toki Pona: The Language of Good |
| `toki_pona_nimi_sin.apkg` | 21 | ku suli, and four ku lili words (pake, apeja, majuna, powe) |
| `toki_pona_ku_lili.apkg` | 40 | the other 24 ku lili words and 16 community words |

Each word has three cards: word to meaning, glyph to word, meaning to word. A card shows the word, its glyph, a short
gloss and a fuller definition.

## Using them

Download an `.apkg` file and open it in Anki (File, Import). The decks are separate: each has its own notes, so
importing one leaves the others and their review history alone. Importing a newer build of a deck you already have
updates its notes and does not duplicate them.

Tags: every note has `toki_pona`. The 120-word and nimi sin decks tag kinds of word (`particle`, `animal`, `number`,
`rare` and so on). The ku lili deck tags the set (`ku_lili` or `community`) and lipu Linku's usage category
(`uncommon`, `obscure` or `sandbox`).

## Building them

    pip install genanki fonttools brotli pillow
    python build_deck.py
    python build_deck_sin.py
    python build_deck_ku_lili.py

The scripts read the nasin nanpa font out of ilo sitelen's `index.html`, so they expect the
[ilo-sitelen](https://github.com/paulbertil/ilo-sitelen) repo checked out beside this one, as `../ilo-sitelen`.

- `words.tsv`, `words_sin.tsv`, `words_ku_lili.tsv`: word, gloss, definition and tags for each deck.
- `build_deck.py`, `build_deck_sin.py`, `build_deck_ku_lili.py`: one script per deck. Each draws the glyph tiles,
  a contact sheet to look them over, and writes the `.apkg`.
- `glyphs/`, `glyphs_sin/`, `glyphs_ku_lili/`: the glyph tiles, 180 px, black on transparent.

The nimi sin deck was built on 2026-11-04 with the font as it was then; building it again gives a newer form of soko.

## Credits and licences

- Glyphs: [nasin nanpa](https://github.com/ETBCOR/nasin-nanpa) 5.0.0-beta.3, by jan Itan (ETBCOR) and contributors,
  MIT License. The tiles are drawn from the font and otherwise untouched. The full licence text is in the font's
  repository.
- Definitions in the ku lili deck (`words_ku_lili.tsv`): [lipu Linku](https://linku.la)
  ([sona Linku](https://github.com/lipu-linku/sona)), fetched 2026-12-06, unchanged, licensed
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). `words_ku_lili.tsv` and `toki_pona_ku_lili.apkg`
  are shared under the same licence.
- Short glosses in the nimi sin and ku lili decks: ilo sitelen's.
- toki pona is by Sonja Lang; sitelen pona is her writing system for it.

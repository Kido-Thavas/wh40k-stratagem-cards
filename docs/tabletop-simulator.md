# Using the decks in Tabletop Simulator

Each `decks/<faction>/` folder contains the deck sheet(s) (`<faction>_01.jpg`, ...), a shared `back.jpg`
and `<faction>.tts.json`.

## Fastest: saved object
1. Run `python scripts/rewrite_urls.py Kido-Thavas wh40k-stratagem-cards` once, commit and push (so the JSON points at your raw URLs).
2. Copy `decks/<faction>/<faction>.tts.json` into
   `Documents/My Games/Tabletop Simulator/Saves/Saved Objects/`
   (macOS: `~/Library/Tabletop Simulator/Saves/Saved Objects/`).
3. In TTS: Objects > Saved Objects, spawn the deck.

(The saved-object JSON was generated to TTS's documented format but has not been verified in the game yet. If it misbehaves, use the manual route below.)

## Manual route (always works)
Objects > Components > Cards > Custom Deck, then:
- Face: raw URL of `<faction>_01.jpg`, Back: raw URL of `back.jpg`
- Number of cards: width 10, height 7, count = cards on that sheet, tick "Back is hidden".
- Repeat per extra sheet; the deck sizes are in `decks/<faction>/*.tts.json` (`CustomDeck`) and the card counts in the README table.

Raw URL pattern: `https://raw.githubusercontent.com/Kido-Thavas/wh40k-stratagem-cards/main/decks/<faction>/<file>`

## Sheet resolution
Sheets default to 4096 px wide (safe for every TTS setup), which makes each card ~409 px wide. For crisper text:
`python scripts/build_deck.py necrons --sheet-width 8192` (check it loads on your machine).
The full-resolution 2926x4096 PNGs stay in `cards/` (git-ignored) and are great for printing or zooming.

# render/ — Vue 3 card renderer (rules-type cards)

Draws **army rules, detachment rules and enhancements** as 2.5×3.5 portrait PNGs
from the Wahapedia export (`data/source/wahapedia/*.csv`). The card look is a Vue 3 + Vite template
(`src/`), so changing the design means editing `src/style.css` and `src/cards/*.vue`.
The Python/Pillow path (`scripts/make_rules_cards.py`) remains available as a fallback. Special Move Types
are left to that path, which creates the separate landscape-card deck.

## Use
```
cd render
npm install
npm run setup                      # one time: downloads Chromium for Playwright (~150 MB)
npm run cards -- adeptus-custodes  # any faction slug from data/factions.json, several allowed
npm run cards -- adeptus-custodes --height 2048   # smaller/faster test run (default 4096)
```
Cards go to the same folders `build_deck.py` already reads:

```
cards/<faction>/army-rule/                       army rule intro, Favoured Ka'tah, each Ka'tah ability
cards/<faction>/<detachment>/detachment-rule/    detachment rule (+ enhancements when they fit together)
cards/<faction>/<detachment>/enhancements/       enhancements, when they do not fit with the rule
cards/<faction>/index-rules.json                 card names for TTS
```
Those three folders are **rebuilt on every run** (old PNGs in them are deleted), so the Pillow cards are never
mixed in with the new ones. `stratagems/` is not touched. Then build decks as before:
`python scripts/build_deck.py <faction>-rules --cards cards/<faction> --kinds army-rule,detachment-rule,enhancements --back <faction>`

## How cards are chosen
* A box in the export (`str11Wrap`: Ka'tah abilities, special moves) becomes one card; the "Favoured Ka'tah" panel is its own card.
* Detachment rule + enhancements share one card when the text stays at a readable size, otherwise they split into
  a rule card and an enhancements card (or one card per enhancement).
* Text is sized up to fill the card (TTS readability). A rule too long for one card continues on several cards,
  labelled 1/2, 2/2 in the banner. If a card still does not fit it prints `! ... does not fit`.
* Banner colour: faction colour from `data/factions.json`; grey-teal for core-rule cards such as Scouts.

## Notes
* Not yet done: stratagem cards (still the PDF route); only the Move chevron has a dedicated icon, and other icon classes use a placeholder.
* The renderer is not wired into `scripts/build_faction.py`; Special Move Types remain a separate landscape deck from the Python path.
* `CHROMIUM_PATH` can point Playwright at an existing Chromium; `CHROMIUM_NO_SANDBOX=1` for containers.
* Fonts: Barlow and Barlow Condensed (SIL Open Font Licence) via @fontsource.


## CI build check

Repository CI installs this package from `package-lock.json` and runs `npm run build`.
This verifies Vue component compilation and the Vite production bundle. The optional Vue
renderer still does not replace the Python faction workflow.

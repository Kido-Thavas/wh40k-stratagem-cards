# Adding a faction or detachment

1. In the print tool, select the faction (all detachments; army rules + detachment rules ticked, "Print backs" optional), then print to PDF at 100%, margins none, background graphics on.
2. Save it as `sources/<group>/<faction>/<faction>.pdf` (core: `sources/core/core.pdf`).
3. List the detachments in `data/factions.json` -> `"detachments": [{"slug": "...", "name": "...", "status": "todo"}]`
   then `python scripts/scaffold.py` (creates `cards/<faction>/<detachment>/` etc.).
4. Extract + build:
   ```bash
   python scripts/extract_cards.py sources/xenos/necrons/necrons.pdf cards/necrons
   python scripts/build_deck.py necrons --base-url https://raw.githubusercontent.com/Kido-Thavas/wh40k-stratagem-cards/main/decks/necrons
   ```
   (All 24 backs already exist in `backs/`; `build_deck.py` uses them.)
5. Set the faction's `"status"` to `"cards-done"` in `data/factions.json`, run `python scripts/status.py` and update the README table.
6. Commit `sources/`, `decks/`, `backs/`, `data/`. Do not commit `cards/*.png` (git-ignored).

## Data files
- `data/source/cards_11e.json`: full 11th Edition stratagem export (flavour text, when/target/effect, detachment).
- `data/stratagems/<faction>.json`: the same data split per faction and detachment.
- Deck JSON (`decks/<faction>/<faction>.tts.json`) cards carry the full rules text in their Description, so hovering a card in TTS shows it.
`scripts/scaffold.py` now builds `cards/<faction>/<detachment>/` folders for every detachment.

## Card folders
```
cards/<faction>/army-rule/
cards/<faction>/<detachment>/detachment-rule/
cards/<faction>/<detachment>/stratagems/
cards/<faction>/<detachment>/enhancements/
```
Stratagems are filed by matching each card title against `data/stratagems/<faction>.json`; check the printed per-detachment counts against `data/factions.json`, and any `_unsorted` warning.
One detachment as its own TTS deck: `python scripts/build_deck.py necrons-canoptek-court --cards cards/necrons --detachment canoptek-court --kinds all --back necrons`.

## Army rules, detachment rules and enhancements
Generated from the Wahapedia CSV export (`data/source/wahapedia/`), no PDF needed:
```bash
python scripts/make_rules_cards.py necrons emperors-children         # 4K, ~1 min per 10 cards
python scripts/make_rules_cards.py --all --height 2048               # everything, smaller/faster
python scripts/build_deck.py necrons-rules --cards cards/necrons --kinds army-rule,detachment-rule,enhancements --back necrons
```
Card styles: army rule (teal, ARMY tag), detachment rule (purple, DP cost + force disposition footer),
enhancement (gold, points cost, UPGRADE / LEADER info). Add `--include-boarding` for Boarding Actions items.
Update the CSVs from https://wahapedia.ru/wh40k11ed/the-rules/data-export/ whenever rules change.

## Card backs
Final coloured backs are in `backs/<slug>.png`. To change one, replace the PNG (about 1512x2112) and re-run `build_deck.py <slug>`, or resize it to `decks/<slug>/back.jpg` (409x573).

# AGENTS.md – wh40k-stratagem-cards

Unofficial fan project: 4K Warhammer 40,000 11th Edition cards (stratagems, army rules, detachment rules, enhancements)
and faction card backs, packaged as Tabletop Simulator (TTS) deck sheets hosted from this GitHub repo
(`Kido-Thavas/wh40k-stratagem-cards`). Read `docs/HANDOFF.md` first for decisions, status and open questions.

## Setup
- Python 3.10+, `pip install -r requirements.txt` (pypdfium2, pillow, numpy).
- `scripts/rules_lib.py` uses available system fonts, with fallbacks if Archivo Black or the configured Linux fonts are missing.
- Optional Vue renderer: Node.js/npm; in `render/`, run `npm install && npm run setup`.

## Commands (run from repo root)
- Stratagem cards from a print-tool PDF: `python scripts/extract_cards.py sources/<group>/<faction>/<faction>.pdf cards/<faction>`
- Rules/enhancement cards from CSVs: `python scripts/make_rules_cards.py necrons emperors-children [--height 2048] [--include-boarding]`
- Backs: final coloured designs live in `backs/<slug>.png` (one per faction, 1512x2112). There is no generator script; `build_deck.py` resizes them into `decks/<slug>/stratagems/back.png` by default. Replace a PNG and re-run `build_deck.py` to change a back.
- TTS decks: `python scripts/build_deck.py <slug> --base-url https://raw.githubusercontent.com/Kido-Thavas/wh40k-stratagem-cards/main/decks/<slug>/stratagems`
  (rules use `decks/<slug>/rules/`; Special Move Types use `decks/<slug>/special-moves/` with the landscape shape.)
- After changing deck output: `python scripts/rewrite_urls.py Kido-Thavas wh40k-stratagem-cards`; `python scripts/status.py` for the README table.

## Conventions / gotchas
- Card geometry: 2.5x3.5 in (180x252 pt), 3x3 grid at (27.6, 44.16) pt in the print-tool PDFs; output 2926x4096 px. Text is vector, so re-render at high DPI, never upscale.
- Faction slugs come from `data/factions.json`; names with a curly apostrophe are normalised (`Emperor’s Children` -> `emperors-children`); Wahapedia "Imperial Agents" = slug `agents-of-the-imperium`.
- TTS sheets are 10x7 with the last slot reserved, so 69 cards per sheet at 4096 px wide (cards ~409 px wide on a sheet).
- `cards/**/*.png` is git-ignored (4K PNGs ~2.5 MB each). Commit `sources/`, `data/`, `decks/`, `backs/`, `assets/`, `scripts/`, `docs/`.
- Do not commit anything that is not source/derived from the user's inputs; card text is Games Workshop IP (fan, non-commercial use).
- Rendering one 4K card takes seconds; run long batches in the background and make them resumable (existing outputs are skipped).

## Open items
See `.ai/handoffs/` (latest record + resume brief in `.ai/briefs/`) and "Open items" in `docs/HANDOFF.md`.

## Working with Claude on claude.ai
The chat sandbox has no network, GitHub/DeepSeek block fetching, and web_fetch can return huge pages. Supply assets as uploads (PDFs, CSV exports, SVG zips) instead of links.

## Card folder layout
`cards/<faction>/army-rule/` and `cards/<faction>/<detachment>/{detachment-rule,stratagems,enhancements}/`. `extract_cards.py` files each stratagem by matching its title against `data/stratagems/<faction>.json`; unmatched PDF cards are skipped with a warning. Old flat or `rules/...` layouts are moved into place on the next run. One detachment as a TTS deck: `build_deck.py <faction>-<det> --cards cards/<faction> --detachment <det> --kinds all --back <faction>`.

## Vue rules-card renderer
`render/` is a Node project that renders army rules, detachment rules and enhancements into the same `cards/<faction>/` folders.
Run `npm run cards -- <slug>` from `render/`; it clears PNGs only in the rule-card folders it regenerates and leaves `stratagems/` untouched.
Special Move Types remain on the Python path and are packaged as a separate landscape deck. The Vue renderer is not yet wired into
`scripts/build_faction.py`; see `render/README.md`. Templates are in `render/src/cards/*.vue` and `render/src/style.css`, planning/splitting
in `render/src/plan.js`, and HTML cleanup in `render/src/clean.js`.

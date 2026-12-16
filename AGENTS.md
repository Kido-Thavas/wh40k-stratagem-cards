# AGENTS.md – wh40k-stratagem-cards

Unofficial fan project: 4K Warhammer 40,000 11th Edition cards (stratagems, army rules, detachment rules, enhancements)
and faction card backs, packaged as Tabletop Simulator (TTS) deck sheets hosted from this GitHub repo
(`Kido-Thavas/wh40k-stratagem-cards`). Read `docs/HANDOFF.md` first for decisions, status and open questions.

## Setup
- Python 3.10+, `pip install -r requirements.txt` (pypdfium2, pillow, numpy).
- Fonts are referenced by Linux paths in `scripts/make_backs.py` and `scripts/rules_lib.py`:
  DejaVu Sans (Bold, Condensed Bold), Liberation Sans/Mono, Archivo Black. On Windows/macOS change the path constants at the top of those files.

## Commands (run from repo root)
- Stratagem cards from a print-tool PDF: `python scripts/extract_cards.py sources/<group>/<faction>/<faction>.pdf cards/<faction>`
- Rules/enhancement cards from CSVs: `python scripts/make_rules_cards.py necrons emperors-children [--height 2048] [--include-boarding]`
- Backs: `python scripts/make_backs.py [slug...]` - black card, white line-art faction emblem (outline of `assets/icons/<slug>.png`), thin white frame, faction name. Black and white only; no icon = generic line emblem.
- TTS decks: `python scripts/build_deck.py <slug> --base-url https://raw.githubusercontent.com/Kido-Thavas/wh40k-stratagem-cards/main/decks/<slug>`
  (rules decks: `build_deck.py <slug>-rules --cards cards/<slug>/rules --recursive --back <slug>`)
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

# Adding a faction or detachment

1. In the print tool, select the faction (all detachments; army rules + detachment rules ticked, "Print backs" optional), then print to PDF at 100%, margins none, background graphics on.
2. Save it as `sources/<group>/<faction>/<faction>.pdf` (core: `sources/core/core.pdf`).
3. List the detachments in `data/factions.json` -> `"detachments": [{"slug": "...", "name": "...", "status": "todo"}]`
   then `python scripts/scaffold.py` (creates `cards/<faction>/<detachment>/` etc.).
4. Extract + build:
   ```bash
   python scripts/extract_cards.py sources/xenos/necrons/necrons.pdf cards/necrons
   python scripts/build_deck.py necrons --base-url https://raw.githubusercontent.com/USER/REPO/main/decks/necrons
   ```
   (`scripts/make_backs.py <slug>` regenerates a back; all 24 already exist in `backs/`.)
5. Set the faction's `"status"` to `"cards-done"` in `data/factions.json`, run `python scripts/status.py` and update the README table.
6. Commit `sources/`, `decks/`, `backs/`, `data/`. Do not commit `cards/*.png` (git-ignored).
## Card back styles
- Generic emblem or faction icon: `python scripts/make_backs.py <slug>` (uses `assets/icons/<slug>.png` when present).
  After changing a back, re-run `build_deck.py` or resize it to `decks/<slug>/back.jpg`.

# Handoff: wh40k TTS cards - vector-icon card backs (2026-12-15)

## Status
- **Done and checked:** stratagem decks for Core (11), Necrons (79), Emperor's Children (55) - extraction counts match the Wahapedia 11e data and all 145 cards matched their data entries; TTS deck JSON carries full rules text as card Description.
- **Done and checked:** `data/factions.json` (23 factions + Core, all detachments + counts), `data/stratagems/<faction>.json`, Wahapedia CSVs in `data/source/wahapedia/`.
- **Done and checked (visually):** 24 card backs in the final style = black card, white line-art emblem, thin white double frame, faction name. 23 factions use an outline of the 64 px screenshot icon (`assets/icons/`), Core a generic emblem. Preview was approved in spirit ("I like the preview"), then user asked for higher fidelity.
- **In progress:** switch backs to the original vector icons from https://certseeds.github.io/wh40k-icon/ (repo Certseeds/wh40k-icon). Code path exists (`assets/svg/<slug>.svg` preferred); the SVG files do **not** exist yet.
- **Built but only partly tested:** `scripts/make_rules_cards.py` (army/detachment/enhancement cards; ran on Necrons at 1024 px = 55 cards, never at 4K, never for other factions); `scripts/build_faction.py` (only `--help` checked); `scripts/svg_basic.py` fallback renderer (only synthetic SVGs).
- **Not started:** direction B (shared Core deck + per-detachment packs), direction A (own stratagem renderer from data + auto-rebuild), 10th edition, other factions' stratagem cards, Core deck extras ("combat patrol").

## Decisions (and why)
- Audience = the owner's own group; priorities: up-to-date > readable in TTS > coverage > fast setup; long-term project.
- Plan "B then A": detachment packs first (cards ~2x sharper than 69-card sheets), then own stratagem renderer + automated rebuild. Core stratagems are their own shared deck.
- Public GitHub repo (accepted risk); credit Wahapedia (done in README); credit wh40k-icon when its SVGs are used (README + `assets/svg/README.md`, CC-BY-NC-SA-4.0).
- Back style: clean black-and-white line art only (grunge and coloured styles removed). DeepSeek script idea tested: placeholder shapes, identical icons across factions -> rejected.
- Editions: 11th first, then 10th. Factions undecided -> adding one must be a single command (`build_faction.py <slug>`).
- Core extras: user wants only "combat patrol" besides the main 11; no combat-patrol data exists in cards_11e.json or the CSVs.

## Changes (this chat; no git history exists in the sandbox)
- Repo working copy = `wh40k-stratagem-cards-v12.zip` (latest). Key files: `scripts/make_backs.py` (rewritten: outline emblems, SVG support), `scripts/svg_basic.py` (new), `scripts/build_faction.py` (new), `scripts/make_rules_cards.py` + `scripts/rules_lib.py`, `AGENTS.md`, `docs/HANDOFF.md`, `.10x/` project state, `.ai/` (this record + brief).
- **Nothing is committed anywhere**: the user must copy the zip over their local repo and commit/push themselves.

## Verification
- Verified: script syntax (all scripts parse); `make_backs.py necrons` runs; backs viewed as a 24-up sheet; card counts vs data.
- **Unverified:** SVG rendering of the real icons (cairosvg path and `svg_basic.py`); TTS saved-object JSON in the game; `build_faction.py` end to end; rules cards at 4K; `rewrite_urls.py` against the live repo.

## Blockers / open questions
1. **SVG files** from the user (GitHub "Download ZIP" of Certseeds/wh40k-icon, or the `svgs` folder zipped). The chat sandbox has no network and web_fetch refused the icon URLs.
2. Leagues of Votann and Tyranids are not in that icon set -> keep the screenshot PNGs unless the user finds vectors.
3. Which "combat patrol" content is meant for the Core deck, and where its data lives.
4. Boarding Actions items in rules cards (default: skipped); which factions to generate rules cards for first.
5. Hosting check (public repo accepted) and Wahapedia/generator licence wording before building the automatic download.

## Next action
When the SVG zip arrives: (1) unzip, list candidate files per faction (`find <dir> -name '*.svg'`), render a contact sheet of candidates next to the tiles in `assets/source/`, pick matches (Emperor's Children 1-4, World Eaters 1-6, Death Guard, Thousand Sons, Space Marines = adeptus-astartes, Agents of the Imperium = probably an inquisition icon); (2) copy chosen files to `assets/svg/<slug>.svg` (add `<slug>.mode` = `light` if an icon draws dark detail on light); (3) `python scripts/make_backs.py`, view the 24-up sheet, refresh `decks/*/back.jpg`; (4) re-zip.

## Skills Review
- ✅ idea-refine: ran to a confirmed direction (B then A).
- ⚠️ init-project: `.10x/` created but never committed (no git history in this sandbox).
- ⚠️ code-quality: font paths are Linux-only in two scripts; `svg_basic.py` is untested on real artwork.
- Environment: no-network sandbox + refused fetches caused repeated "please upload" requests; large web_fetch results ignored the token limit (icon site, Wahapedia page). Prefer user uploads and Wahapedia's CSV export; record this up front in AGENTS.md (done below).

## Update (same day): vector backs done
All 24 backs now use assets/svg/<slug>.svg (23 from wh40k-icon, Core = elites.svg, Necrons keeps coffin frame, thousand-sons.svg fixed). backs/*.png regenerated; decks/{core,necrons,emperors-children}/back.jpg refreshed (other decks have no back.jpg yet). Not committed. Not re-run: TTS JSON, rules decks.

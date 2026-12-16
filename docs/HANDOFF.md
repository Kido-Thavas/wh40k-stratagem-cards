> Note (Dec 2026): `make_backs.py`, `svg_basic.py`, `run.py`, `add_faction.py` and the grunge/windows back scripts were removed. Backs are the final coloured PNGs in `backs/`. Add a faction with `scripts/build_faction.py <slug>`. Older notes below refer to the removed scripts.

# Handoff (compiled from the original claude.ai chat, Dec 2026)

## What the user wants
- Stratagem cards readable in TTS (4K), one card back **per faction**, plus army rules, detachment rules and enhancements as cards.
- Everything hosted in the user's GitHub repo; more factions/detachments will be added over time.
- Keep token/compute use low (prefer scripts over reading big pages/files into context).

## Status
| Item | State |
|---|---|
| Stratagems: Core (11), Necrons (79), Emperor's Children (55) | done; PDFs in `sources/`, deck sheets in `decks/` |
| Other 20 factions' stratagems | todo; user prints a PDF per faction from the generator (same layout) and uploads it |
| Data | `data/source/cards_11e.json` (full 11e stratagems), `data/stratagems/<faction>.json`, `data/factions.json` (all detachments + counts), Wahapedia CSVs in `data/source/wahapedia/` |
| TTS hover text | Core/Necrons/EC deck JSONs carry rules text in each card's Description |
| Rules cards | generator done (`make_rules_cards.py`): army = teal, detachment = purple + DP cost + force-disposition footer, enhancement = gold + points cost. User approved the army design and the revised detachment/enhancement design was shown (final sample liked? not yet confirmed). ~1,170 cards total (82 army, 274 detachment, 818 enhancement) – not generated at 4K yet |
| Backs | **Decision: clean black-and-white line style.** All 24 backs generated: 23 factions use an outline of their real icon (`assets/icons/<slug>.png`, cut from the user's lexmechanic screenshots in `assets/source/`), Core uses a generic line emblem |

## Open items / questions for the user
1. Include Boarding Actions items (59 detachment rules, 117 enhancements)? Default: skipped.
2. Which factions to generate rules cards for first (suggested: Necrons, Emperor's Children at 4K).
3. Provide icons for Chaos + Xenos factions, Core, Necrons, Emperor's Children (same tile screenshots from lexmechanic.com; 64 px icons get rebuilt as crisp glyphs).
4. Core: data has 47 core stratagems (Core 10, Boarding Actions 5, Challenger 9, Core Abilities 22, Mission Pack 1); the PDF only covered the 11 main ones.
5. (done) Backs are the final coloured set in `backs/`; the old generator scripts were removed.
6. The TTS saved-object JSON is generated to TTS's format but **untested in-game**; manual Custom Deck route is in `docs/tabletop-simulator.md`.

## Known limitations
- Some card titles in the PDFs are truncated by the generator ("Quantum Flare-Shie…"); full names come from the Wahapedia data (used for TTS names).
- Icons are only 64 px in the user's screenshot, so emblems are smooth reconstructions, not vector originals.
- GitHub pages are not fetchable by Claude (robots); Wahapedia pages are very large, so use the CSV export.

## Decisions (idea-refine session, Dec 2026)
- Audience: the owner's own group. Priorities: 1) always current after rules changes, 2) readable in TTS, 3) coverage, 4) quick setup. Long-term project.
- Plan: **B then A** – B = small readable decks (a shared **Core deck** + a **detachment pack** per detachment: army rule, detachment rule, stratagems, enhancements); A = own stratagem renderer from `data/` (pguetschow generator = visual reference only) + automated rebuild when the Wahapedia export changes.
- Hosting: public GitHub repo (accepted). **Credit Wahapedia** wherever its data export is used (done in README; Wahapedia asks for a mention).
- Factions played are undecided -> every faction must be cheap to add: `scripts/build_faction.py <slug>`.
- Editions: 11th first, then 10th (plan a `data/source/<edition>/` layout when 10th starts).
- Core deck scope: main 11 core stratagems plus "combat patrol" only (NOT Boarding Actions, Challenger, Core Abilities, Mission Pack). **Unresolved:** no combat-patrol data exists in cards_11e.json (`combatPatrols` empty) or the Wahapedia CSVs; ask the user where it lives.
- New card design proposed via a DeepSeek share link (https://chat.deepseek.com/share/lf8wnx9se9shr57h5c) – Claude could not open it (bot protection). Needs the design pasted/exported before viability can be tested.

## Back design test (user's DeepSeek script, tested Dec 2026)
- Script draws procedural placeholder shapes in a faction colour with frame + name. Fast (0.26 s/card) and consistent, but: Astra Militarum and Space Marines get the identical "wings" V, Chaos Daemons/Knights/CSM/World Eaters share one star, Aeldari/Necrons/Votann share one "rune", and shapes like sword/aquila/helm/claw/eye/spike/jaw are undefined and fall back to a square. Faction identity = colour only. It also needs `arial.ttf` (falls back to a tiny default font that makes the name unreadable on machines without Arial) and the name text is low contrast.
- Kept from it: the per-faction colours (now `color` in `data/factions.json`), the coloured double frame and the faction name.
- Final decision (Dec 2026): drop the grunge look and colours; backs are clean white line art on black (`make_backs.py`). The DeepSeek script's coloured frame idea was not kept.
- Icons: all 23 faction icons extracted from the user's clearer screenshots (~64 px each, so very fine detail such as Space Marines wing feathers is limited by the source). Better source = SVG/PNG saved from lexmechanic.com; drop it in `assets/icons/<slug>.png` and re-run `make_backs.py`. Core still needs an icon (optional).
- The faction/count JSON the user pasted differs from the 11th-edition data (e.g. Necrons 63/12 vs 79/16, Emperor's Children 51/10 vs 55/11); possibly the 10th-edition list. Kept for the later 10th-edition work.

## Icon fidelity (Dec 2026)
- User wants backs "at least like the original icon" and pointed to https://certseeds.github.io/wh40k-icon/ (SVG icons; licence CC-BY-NC-SA-4.0 etc.).
- `make_backs.py` now prefers `assets/svg/<slug>.svg` (vector, exact) over the 64 px PNGs; renderer = cairosvg -> ImageMagick/Inkscape -> built-in `scripts/svg_basic.py` (tested on synthetic SVGs only, not yet on the real icon files).
- Chat sandbox cannot download (no network) and web_fetch refused the icon SVG URLs, so the user must supply the SVGs (GitHub 'Download ZIP' of Certseeds/wh40k-icon) or drop them into `assets/svg/`.
- That icon set has no Leagues of Votann or Tyranids icons: keep the screenshot PNGs for those two.
- Likely source names: adepta-sororitas, adeptus-custodes, adeptus-mechanicus, astra-militarum, grey-knights, imperial-knights (or questor-imperialis), adeptus-astartes (Space Marines), chaos-daemons(-2), questor-traitoris (Chaos Knights), heretic-astartes (CSM), death-guard, emperors-children-1..4, thousand-sons(-2,-3), world-eaters-1..6, necrons/orks/eldar/durhkari/genestealer_cult/tau_empire folders; Agents of the Imperium probably an inquisition-0x icon. Pick by comparing with the screenshot tiles in `assets/source/`.

# Warhammer 40,000 11th Edition Stratagem Cards for Tabletop Simulator

4K portrait stratagem and rules cards (2.5:3.5), square Special Move Type cards, faction backs and **lossless PNG TTS deck sheets**.
Card text is rendered at high resolution rather than upscaled; PNG is the default sheet format to avoid JPEG compression blur.

> Unofficial fan project. Warhammer 40,000 and all associated rules text are (c) Games Workshop.
> Not endorsed by Games Workshop. Scripts are MIT; card content remains GW's IP.

## Credits and data
- Rules text and stratagem/enhancement data: **[Wahapedia](https://wahapedia.ru/)** data export (https://wahapedia.ru/wh40k11ed/the-rules/data-export/). Thank you to Wahapedia; please support them.
- Card layout is modelled on [pguetschow/warhammer-40k-stratagem-card-generator](https://github.com/pguetschow/warhammer-40k-stratagem-card-generator) (visual reference only; no code copied).
- Faction emblems (when vector icons are added): [wh40k-icon](https://github.com/Certseeds/wh40k-icon) by Certseeds, shitake and farvig, CC-BY-NC-SA-4.0 (non-commercial, attribution, share-alike).
- Warhammer 40,000 is (c) Games Workshop Limited. Unofficial fan project, non-commercial, not endorsed by Games Workshop.

## Layout
```
data/factions.json        every faction (+ detachments as you add them), expected counts, status
sources/<group>/<faction>/ source print-tool PDFs
cards/<faction>/          full-resolution PNGs (git-ignored): army-rule/, special-move-types/,
                          and <detachment>/{detachment-rule,stratagems,enhancements}/
decks/<faction>/
  stratagems/             portrait stratagem TTS deck sheets (10x7), back and saved-object JSON
  rules/                  portrait army/detachment rules and enhancement TTS deck
  special-moves/          square 7x7 Special Move Types TTS deck (when present)
backs/<faction>.png       card backs, one per faction (final coloured design, used as-is by build_deck)
scripts/                  build_faction, extract_cards, make_rules_cards, build_deck, scaffold, rewrite_urls, status
docs/                     TTS guide, how to add a faction
```

## Add a faction (one command)
Drop the faction's print-tool PDF at `sources/<group>/<faction>/<faction>.pdf` (slugs: `data/factions.json`), then:
```bash
python scripts/build_faction.py orks
```
That builds all generated decks beneath one faction folder:
`decks/<faction>/stratagems/`, `decks/<faction>/rules/`, and—when the export contains
Special Move Types—`decks/<faction>/special-moves/`.
Editions: 11th Edition first, 10th Edition afterwards (see `docs/HANDOFF.md`).

## Project context and contributing

The living project guide is in [`docs/project-context/`](docs/project-context/README.md). Start there before planning features, removing code, changing workflows or handing work to another coding assistant. It includes verified status, architecture, accepted decisions, a prioritised backlog and testing/release rules.

## Quick start
```bash
pip install -r requirements.txt
python scripts/extract_cards.py sources/xenos/necrons/necrons.pdf cards/necrons      # 4K PNGs
python scripts/build_deck.py necrons --base-url https://raw.githubusercontent.com/Kido-Thavas/wh40k-stratagem-cards/main/decks/necrons/stratagems
```
See [docs/tabletop-simulator.md](docs/tabletop-simulator.md) and [docs/adding-a-faction.md](docs/adding-a-faction.md).
For a reusable guide to creating and maintaining GitHub projects, see
[docs/repository-creation-playbook.md](docs/repository-creation-playbook.md).

## GitHub Actions

Every push and pull request runs the CI workflow: unit tests, Python compilation,
JSON validation, and a 2048 px Core smoke build.

Use **Actions > Build faction > Run workflow** for an on-demand faction build.
Choose a faction slug from `data/factions.json`, a card height, the image format (PNG is recommended), and whether to
include rules, enhancements and special moves. The workflow uploads the generated deck folders
as an artifact and opens a deck-publication pull request. Merge that pull request to publish the
TTS PNG sheets, backs and saved-object JSON to the main branch; the JSON's raw image URLs only work
after publication. JPG remains available as a smaller optional format. Cards are filed by their
Wahapedia detachment and the generated TTS card names include the detachment in brackets.
All generated files for one faction live under a single `decks/<faction>/` folder, with stratagems, rules and special moves separated into subfolders. Legacy sibling folders are removed when that faction is rebuilt. Full-resolution source card PNGs remain git-ignored.

## Status
Counts come from `data/source/cards_11e.json` (Wahapedia 11th Edition export, 2026-10-21). Every faction's detachments and stratagems are listed in `data/factions.json` and `data/stratagems/<faction>.json`.

| Group | Faction | Stratagems | Detachments | Status |
|---|---|---|---|---|
| Core | Core | 47 | 5 | partial (Core only; Boarding Actions, Challenger, etc. todo) |
| Imperium | Adepta Sororitas | 44 | 9 | cards-done |
| Imperium | Adeptus Custodes | 49 | 15 | todo |
| Imperium | Adeptus Mechanicus | 63 | 13 | todo |
| Imperium | Astra Militarum | 65 | 13 | todo |
| Imperium | Grey Knights | 53 | 11 | todo |
| Imperium | Agents of the Imperium | 38 | 7 | todo |
| Imperium | Imperial Knights | 39 | 8 | todo |
| Imperium | Space Marines | 158 | 39 | todo |
| Chaos | Chaos Daemons | 66 | 13 | todo |
| Chaos | Chaos Knights | 39 | 8 | todo |
| Chaos | Chaos Space Marines | 105 | 20 | todo |
| Chaos | Death Guard | 57 | 12 | todo |
| Chaos | Emperor's Children | 55 | 11 | cards-done |
| Chaos | Thousand Sons | 57 | 12 | todo |
| Chaos | World Eaters | 47 | 10 | todo |
| Xenos | Aeldari | 100 | 20 | todo |
| Xenos | Drukhari | 61 | 13 | todo |
| Xenos | Genestealer Cults | 57 | 12 | todo |
| Xenos | Leagues of Votann | 59 | 12 | todo |
| Xenos | Necrons | 79 | 16 | cards-done |
| Xenos | Orks | 48 | 15 | todo |
| Xenos | T'au Empire | 39 | 9 | todo |
| Xenos | Tyranids | 67 | 14 | todo |

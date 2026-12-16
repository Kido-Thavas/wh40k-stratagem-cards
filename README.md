# Warhammer 40,000 11th Edition Stratagem Cards for Tabletop Simulator

4K stratagem cards (2926 x 4096 px, 2.5:3.5), faction card backs and ready-to-load TTS deck sheets, built from
stratagem-print PDFs. Card text is vector, so cards are re-rendered at high resolution rather than upscaled.

> Unofficial fan project. Warhammer 40,000 and all associated rules text are (c) Games Workshop.
> Not endorsed by Games Workshop. Scripts are MIT; card content remains GW's IP.

## Layout
```
data/factions.json        every faction (+ detachments as you add them), expected counts, status
sources/<group>/<faction>/ source print-tool PDFs
cards/<faction>/          full 4K PNGs (git-ignored; regenerate or attach to Releases)
decks/<faction>/          TTS deck sheets (10x7), back, <faction>.tts.json
backs/<faction>.png       card backs, one per faction (black and white line art)
scripts/                  extract_cards, make_backs, build_deck, scaffold, rewrite_urls, status
docs/                     TTS guide, how to add a faction
```

## Quick start
```bash
pip install -r requirements.txt
python scripts/extract_cards.py sources/xenos/necrons/necrons.pdf cards/necrons      # 4K PNGs
python scripts/build_deck.py necrons --base-url https://raw.githubusercontent.com/USER/REPO/main/decks/necrons
```
See [docs/tabletop-simulator.md](docs/tabletop-simulator.md) and [docs/adding-a-faction.md](docs/adding-a-faction.md).

## Status
Counts are the expected stratagem/detachment totals (lexmechanic.com data snapshot 2026-10-26); `Detachments` will be listed in `data/factions.json` as each faction is added.

| Group | Faction | Stratagems | Detachments | Status |
|---|---|---|---|---|
| Core | Core | 11 |  | cards-done |
| Imperium | Adepta Sororitas | 44 | 10 | todo |
| Imperium | Adeptus Custodes | 49 | 15 | todo |
| Imperium | Adeptus Mechanicus | 63 | 13 | todo |
| Imperium | Astra Militarum | 65 | 13 | todo |
| Imperium | Grey Knights | 53 | 11 | todo |
| Imperium | Agents of the Imperium | 38 | 7 | todo |
| Imperium | Imperial Knights | 39 | 8 | todo |
| Imperium | Space Marines | 158 | 39 | todo |
| Chaos | Chaos Daemons | 66 | 14 | todo |
| Chaos | Chaos Knights | 39 | 8 | todo |
| Chaos | Chaos Space Marines | 105 | 20 | todo |
| Chaos | Death Guard | 57 | 13 | todo |
| Chaos | Emperor's Children | 55 | 11 | cards-done |
| Chaos | Thousand Sons | 57 | 12 | todo |
| Chaos | World Eaters | 47 | 10 | todo |
| Xenos | Aeldari | 95 | 20 | todo |
| Xenos | Drukhari | 62 | 14 | todo |
| Xenos | Genestealer Cults | 57 | 12 | todo |
| Xenos | Leagues of Votann | 59 | 12 | todo |
| Xenos | Necrons | 79 | 16 | cards-done |
| Xenos | Orks | 48 | 17 | todo |
| Xenos | T'au Empire | 39 | 9 | todo |
| Xenos | Tyranids | 67 | 14 | todo |

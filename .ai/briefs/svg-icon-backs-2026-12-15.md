# Resume brief - wh40k TTS cards: vector-icon backs (2026-12-15)

You are continuing a fan project: 4K Warhammer 40k 11th Edition stratagem/rules/enhancement cards and faction card backs for Tabletop Simulator, hosted in the user's public GitHub repo (Kido-Thavas/wh40k-stratagem-cards). Read `AGENTS.md` first, then `.ai/handoffs/svg-icon-backs-2026-12-15.md` (full state) and `docs/HANDOFF.md` (history).

**Goal of this session:** make every faction's card back use the original vector faction icon (from https://certseeds.github.io/wh40k-icon/, repo Certseeds/wh40k-icon, CC-BY-NC-SA-4.0), in the approved style: black card, white line-art outline of the emblem, thin white double frame, faction name. The user wants the icon "at least like the original" (the current outlines come from 64 px screenshots and lose detail).

**State:** 24 backs exist (23 from screenshot PNGs in `assets/icons/`, Core generic). `scripts/make_backs.py` already prefers `assets/svg/<slug>.svg` (renderers: cairosvg -> ImageMagick/Inkscape -> `scripts/svg_basic.py`, the last only tested on synthetic SVGs). **No SVG files exist yet** - the sandbox could not download them; ask the user for the repo ZIP (GitHub Code > Download ZIP) or the `svgs` folder.

**First action:** when the SVGs are available, build a candidate contact sheet per faction next to the screenshot tiles (`assets/source/tiles_*.png`), choose matches, copy to `assets/svg/<slug>.svg`, run `python scripts/make_backs.py`, view the 24-up sheet, refresh `decks/{core,necrons,emperors-children}/back.jpg` (409x573 JPEG q92), re-zip.

**Do not redo:** extraction/counts (verified 11/79/55), data files, backs style decision (no grunge, no colours), Wahapedia credit.
**Caveats:** Votann and Tyranids have no icon in that set (keep PNG); Linux font paths in `make_backs.py` and `rules_lib.py`; nothing is committed (user copies the zip over their repo and commits); TTS JSON untested in-game. Keep token use low: prefer uploads and CSV exports over fetching big pages.

# Vector-icon card backs

Status: done 2026-12-15 (Necrons with coffin frame, Core = elites.svg).

## Steps (in order)
1. Copy the 23 matched SVGs to assets/svg/<slug>.svg. Verify: 23 files.
2. Fix thousand-sons.svg (fill="" renders blank). Apply the Necrons choice. Note both edits in assets/svg/README.md.
3. Add wh40k-icon credit to README.md (CC-BY-NC-SA-4.0).
4. `python scripts/make_backs.py`; check the 24-card sheet for doubled or lost lines.
5. Refresh decks/{core,necrons,emperors-children}/back.jpg (409x573, JPEG q92).
6. Update the handoff note, zip the repo.

## Open decisions
- Necrons: ankh only (recommended) or with the coffin frame.
- Core: keep generic emblem (recommended) or use elites.svg.

## Never
Card extraction, data files, colours or grunge, commits or pushes.

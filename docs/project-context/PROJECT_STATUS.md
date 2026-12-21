# Project status

_Last checked: 2026-12-21. Repository: [Kido-Thavas/wh40k-stratagem-cards](https://github.com/Kido-Thavas/wh40k-stratagem-cards)._

## Purpose

Generate readable Warhammer 40,000 11th Edition cards and Tabletop Simulator (TTS) decks from Wahapedia exports and user-supplied faction print-tool PDFs. The project is intended for the owner's gaming group and is a long-term, incrementally maintained repository.

## Verified repository baseline

- Default branch: `main`.
- Main commit inspected: `008c937efe7a62f56cd001c8bb460b9ae8094695` (merged publication PR #24).
- Main README describes 4K portrait stratagem/rules cards, faction backs and lossless PNG TTS sheets.
- Main build workflow: `scripts/build_faction.py <faction>`; generated decks are grouped under `decks/<faction>/`.
- Main CI workflow runs Python unit tests, Python compilation, JSON validation and a Core smoke build.
- Wahapedia is the stated source for rules and stratagem/enhancement data; faction PDF inputs are stored under `sources/`.
- Generated full-resolution card PNGs under `cards/` are git-ignored; deck assets under `decks/` are publishable outputs.

## Active pull requests and branches

### PR #25 — TTS Special Move fix review

- [Pull request #25](https://github.com/Kido-Thavas/wh40k-stratagem-cards/pull/25)
- Head branch: `feat/tts-special-move-fix-review`.
- Base: `main`.
- At inspection: open, 43 files changed, 60 commits, mergeable reported true and merge state clean.
- Listed check runs for the inspected head SHA completed successfully: validate, CodeQL, Python analysis, Actions analysis and build. The combined commit status endpoint nevertheless reported `pending` with no status entries; inspect the live PR checks again before making a merge decision.
- Scope includes Vue renderer files, Python card/deck generation changes, TTS workflow validation, docs and tests. This is not a documentation-only PR.
- **Do not merge solely because checks pass.** Review the full diff and validate the TTS object schema, all card counts/geometries, cache behaviour, generated output and preservation of existing stratagem/title-repair functionality.
- The PR's validation patch hard-codes particular Special Move geometry (single-card and multi-card cases) and a 10x7 stratagem sheet. Confirm these assumptions against the generator's actual layout algorithm and all relevant factions; tests must validate invariants rather than accidentally lock one example.

### PR #24 — published Adeptus Custodes decks

- [PR #24](https://github.com/Kido-Thavas/wh40k-stratagem-cards/pull/24) is merged.
- Merge commit: `008c937efe7a62f56cd001c8bb460b9ae8094695`.
- This publication PR merged generated deck assets; it is not the renderer integration.

### PR #11 — earlier design / renderer work

- [PR #11](https://github.com/Kido-Thavas/wh40k-stratagem-cards/pull/11) was open at the time it was inspected in the prior project session. Re-check its current state before acting; do not assume it is still open or safe to merge.

### Vue renderer branch

- `feat/vue-card-renderer` was compared with main during this review.
- The compare endpoint reported a diverged history (60 ahead, 16 behind in that comparison). Treat this as a warning to inspect merge-base and file-level diffs; do not assume a clean fast-forward or merge.
- PR #25 includes the Vue renderer. Keep renderer work isolated from unrelated refactors until its production integration is understood.

## Known user-accepted product direction

- Preserve the existing card identity while moving toward a Codex-inspired visual direction.
- Provide coordinated Army Rules, Detachment Rules and Enhancements templates.
- Use separate cards for individual rules.
- Enhancements should look tactical, not like relics.
- Prioritise legible typography, clear headings, labelled conditions/effects and consistent spacing.
- TTS readability and reliable spawning are release requirements, not optional polish.
- Faction-specific Special Move Types (for example Adeptus Custodes Martial Ka'tah) must be supported without special-casing only one faction.

## Current next actions

1. Review PR #25 file-by-file, especially `scripts/build_deck.py`, `scripts/special_move_cards.py`, `scripts/special_move_style.py`, `scripts/build_faction.py`, tests and both workflows.
2. Confirm the TTS saved-object schema and face/back URLs; test one-card and multi-card Special Move decks and a normal stratagem deck in TTS.
3. Verify that the renderer does not silently remove/overwrite stratagems or break existing title repair, and clarify whether it is optional or part of the canonical faction build.
4. Reconcile older statements in `docs/HANDOFF.md` with current code and merged PRs. Treat old notes as historical until re-verified.
5. Only after review, decide whether to request PR changes, split work, or merge. User approval is required.

## Known uncertainties

- The precise root cause of the Special Move spawn/display problem has not been conclusively proven in this document.
- The effect of TTS texture caching and whether content-hashed texture filenames are required remains a hypothesis until tested.
- Real in-game validation across one-card and multi-card decks is not established merely by passing CI.
- The latest status of PR #11 and branch list must be fetched from GitHub before any branch cleanup.

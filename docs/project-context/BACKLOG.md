# Product and engineering backlog

This backlog is the shared place to propose, add, remove, prioritise and refine repository work. Items are not approved implementation instructions unless marked Planned.

## Priority guide

- **P0 — release blocker:** breaks build, corrupts output, prevents TTS import/spawn, loses cards or exposes secrets.
- **P1 — important:** core functionality, data correctness, renderer integration, broad faction compatibility.
- **P2 — quality:** visual polish, usability, performance, documentation and maintainability.
- **P3 — future:** exploratory features and optional enhancements.

## Active / planned work

| ID | Priority | Item | Status | Acceptance evidence |
|---|---:|---|---|---|
| B-001 | P0 | Resolve Special Move TTS display/spawn issue for one-card and multi-card decks. | In review via PR #25; root cause not yet proven. | TTS import and in-game test; correct face/back, orientation, sizing and card count. |
| B-002 | P0 | Review PR #25 end-to-end before merge. | In progress. | File-by-file review, CI, output inspection and TTS validation; no regressions. |
| B-003 | P1 | Verify and improve stratagem sheet resolution/readability in TTS. | Planned. | Compare per-card effective pixel dimensions; inspect output and TTS zoom. |
| B-004 | P1 | Decide and implement safe Vue renderer integration. | Planned. | One canonical build path; no deletion of stratagems; reproducible output and tests. |
| B-005 | P1 | Make Special Move layout and back sizing data-driven for other factions. | Planned / partly implemented in PR #25. | Tests cover portrait, square and landscape source cases and varying card counts. |
| B-006 | P1 | Preserve correct detachment sorting and faction folder output. | Ongoing requirement. | Integration test validates each generated card's destination. |
| B-007 | P2 | Keep Codex-inspired Army Rules, Detachment Rules and tactical Enhancements templates consistent. | Design direction accepted; implementation review pending. | Visual samples and text legibility checks at target TTS size. |
| B-008 | P2 | Establish content-hashed/versioned image URLs if TTS cache tests show stale textures. | Investigation only. | Repeated import after changed image proves cache-safe behaviour. |
| B-009 | P2 | Reconcile `docs/HANDOFF.md`, `AGENTS.md`, README and actual implementation. | Planned. | One consistent current guide; historical notes clearly dated. |
| B-010 | P2 | Add faction coverage dashboard from canonical data and build/test status. | Proposed. | Status is generated from data and actual artifacts, not manually duplicated. |

## Add new work

Create an item with a unique ID and include:
- Problem / user outcome
- Priority and reason
- Proposed scope and explicit non-goals
- Affected modules, data, workflows and outputs
- Acceptance criteria and regression tests
- Dependencies, risk and migration plan
- Status: Proposed, Planned, In progress, In review, Verified, Done, Blocked, Deferred or Retired

## Removal / deprecation queue

No feature should be removed merely because it looks unused. For each removal:
1. Search code, workflows, docs, generated outputs and external consumers.
2. Identify whether it is a user-facing feature, compatibility path or historical artifact.
3. Provide a replacement or migration if needed.
4. Add tests proving remaining paths still work.
5. Remove in a focused PR and record the decision here and in CHANGELOG.

Current removal candidates: none approved. Review duplicated/stale handoff documentation before deleting any files.

## Ideas parking lot

Add ideas here without interrupting active P0/P1 work. Examples to evaluate later:
- 10th Edition data and output support.
- Better preview/gallery for generated cards.
- Automated data-export update detection.
- Additional TTS deck grouping and print/export formats.

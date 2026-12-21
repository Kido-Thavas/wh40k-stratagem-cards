# Accepted decisions and decision log

Only accepted decisions belong in this file. Ideas and unresolved questions belong in [BACKLOG.md](BACKLOG.md).

## Product and visual decisions

| ID | Decision | Status / notes |
|---|---|---|
| D-001 | Preserve the existing card identity while taking a Codex-inspired visual direction. | Accepted by user. |
| D-002 | Maintain three coordinated card templates: Army Rules, Detachment Rules and Enhancements. | Accepted by user. |
| D-003 | Individual rules are arranged as separate cards. | Accepted by user. |
| D-004 | Enhancement cards use tactical styling rather than relic styling. | Accepted by user. |
| D-005 | Prioritise readable typography, clear headings, labelled conditions/effects and consistent spacing. | Accepted by user. |
| D-006 | TTS readability, correct sizing and reliable spawning are essential acceptance criteria. | Accepted by user. |
| D-007 | Generated decks are grouped beneath `decks/<faction>/`, separated by deck type. | Implemented in main README and merged publication work; verify generator on changes. |
| D-008 | Use faction-specific final card backs from `backs/<slug>.png`. | Existing repository convention; do not replace without approval. |

## Data, licensing and attribution

| ID | Decision | Status / notes |
|---|---|---|
| D-009 | Wahapedia export is the stated source for rules and stratagem/enhancement data. | Documented in README; preserve attribution and source terms. |
| D-010 | Treat Games Workshop rules/card content as third-party IP; keep the project non-commercial and preserve its disclaimer/credits. | Existing README position; review rights before reusing external assets or code. |

## Engineering principles

| ID | Decision | Status / notes |
|---|---|---|
| D-011 | Prefer a single canonical source for faction and detachment metadata. | Required architecture principle; avoid duplicated faction lists. |
| D-012 | Keep Special Move Types adaptable across factions rather than hard-coding Custodes-only logic. | Accepted requirement from user. |
| D-013 | Do not merge PRs or remove branches/features without explicit user approval. | Collaboration safety rule. |
| D-014 | Require regression tests for fixes to deck geometry, card sorting, image sizing and saved-object JSON. | Project quality rule. |

## Open decisions to resolve

- Whether Vue becomes the canonical rules/enhancement renderer or remains an optional preview tool.
- The supported TTS object schema for a single card versus a multi-card custom deck; verify with official TTS documentation and in-game tests.
- Whether texture URLs need content hashes/versioning to avoid stale TTS cached images.
- General Special Move layout policy: supported aspect ratios, maximum sheet dimensions, grid selection and back-image padding.
- Whether 10th Edition support should be added and how edition-specific data should be separated.
- Core deck scope and the source for Combat Patrol data; historical handoff notes indicate this was unresolved.

# Architecture and repository map

This is a living map. Verify paths and interfaces in source before modifying them.

## Data and source assets

| Path | Role |
|---|---|
| `data/factions.json` | Faction slugs, detachments, counts and status metadata. |
| `data/source/` | Source exports, including the Wahapedia 11th Edition data and Wahapedia CSVs. |
| `data/stratagems/<faction>.json` | Stratagem data split by faction/detachment. |
| `sources/<group>/<faction>/` | User-provided faction print-tool PDFs. |
| `assets/` | Supporting visual assets and faction icon sources. |
| `backs/<faction>.png` | Final faction card backs; use the approved design as the source asset. |

## Generation pipeline (main baseline)

| Area | Main paths | Responsibility |
|---|---|---|
| Faction orchestration | `scripts/build_faction.py` | Runs the faction build pipeline. |
| PDF extraction | `scripts/extract_cards.py` | Extracts stratagem card faces from print-tool PDFs and files them into faction/detachment folders. |
| Rules generation | `scripts/make_rules_cards.py`, `scripts/rules_lib.py` | Generates Army Rule, Detachment Rule and Enhancement faces from data/CSV sources. |
| Special Move generation | `scripts/special_move_cards.py`, `scripts/special_move_style.py` | Generates faction Special Move Type card faces. |
| TTS deck packaging | `scripts/build_deck.py` | Packs face images and backs into sheets and saved-object JSON. |
| URL publication | `scripts/rewrite_urls.py` | Rewrites saved-object image URLs for repository-hosted assets. |
| Status reporting | `scripts/status.py` | Updates/reports faction completion status. |
| Faction scaffolding | `scripts/scaffold.py` | Creates expected faction folders. |

## Renderer

- The Vue/Vite renderer lives under `render/` on the renderer development line and is included in PR #25.
- Its README and scripts describe a Node-based renderer for Army Rules, Detachment Rules and Enhancements.
- At the inspected main baseline, the README says the Vue renderer is not yet wired into `scripts/build_faction.py`.
- Confirm the exact state on the PR head before changing the integration. Do not assume a renderer branch is production-ready just because its build succeeds.
- Keep the Python and Vue paths' responsibilities explicit; avoid two independent sources of truth for card planning, text cleanup, sizing or output folder ownership.

## Output layout (main README contract)

```
cards/<faction>/
  army-rule/
  special-move-types/
  <detachment>/
    detachment-rule/
    stratagems/
    enhancements/

decks/<faction>/
  stratagems/
  rules/
  special-moves/   # when present

decks/<faction>/<deck-type>/
  card sheet image(s)
  back image
  TTS saved-object JSON
```

Full-resolution generated face PNGs under `cards/` are git-ignored. The generated deck assets under `decks/` are intended for publication and TTS import.

## Important integration boundaries

- Faction slug and detachment metadata should come from the canonical data files, not duplicated hard-coded lists.
- Preserve the faction folder hierarchy and detachment sorting.
- Keep Special Move Type handling data-driven so other factions can use the same path.
- Keep the back image's aspect ratio; pad/crop according to an explicit policy, never distort it to fit a different card orientation.
- TTS face dimensions, grid counts, card count, saved-object `Name`, `CustomDeck`, `CardID`, `SidewaysCard`, transforms and URLs form one contract. Test them together.
- The renderer must not delete or overwrite stratagem outputs when regenerating rule cards.
- URL generation and output filenames must remain consistent with the files actually published to the repository.
- Generated output must be deterministic where practical; avoid stale files being mistaken for current output.

## Change impact checklist

Before changing a generator or output contract, identify:
1. All callers and workflows.
2. All consumers of its output paths and filenames.
3. Tests and fixtures that encode the current contract.
4. README and TTS guide instructions that users follow.
5. Existing published deck assets that may need regeneration.
6. Migration or rollback path if the output schema changes.

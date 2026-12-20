# Codex Field Manual — card design prototype

**Status:** Visual prototype only; not wired into the production renderer.  
**Branch:** `design/codex-field-manual-prototype`  
**Preview:** [Three-template SVG prototype](../assets/codex-field-manual-prototype.svg)

## Design thesis

A battlefield reference should read like a field manual: warm archival stock, confident black typography, restrained technical notation, and faction colour used as an identification system rather than decoration.

The three templates share one grid and type system. Their differences are semantic: Army Rules explain the faction's operating doctrine, Detachment Rules describe a specialised doctrine, and Enhancements read as practical equipment specifications.

## Invariants to preserve

- Physical card ratio remains **2.5 × 3.5 in** (180 × 252 pt).
- Standard render target remains **2926 × 4096 px**.
- Existing faction name, faction emblem, source attribution, and kind identity remain present.
- Keep current kind accents unless later review calls for a deliberate migration:
  - Army Rule: teal `#067664`
  - Detachment Rule: violet `#563480`
  - Enhancement: ochre `#A0700C`
- Keep each named rule panel on its own card; do not flatten multiple abilities into one card.
- Preserve detachment points, enhancement points, force-disposition chips, and LEADER restrictions.

## Shared visual system

| Token | Value | Use |
|---|---|---|
| Paper | `#EEE9DC` | Main card surface |
| Paper shadow | `#D8D1C2` | Secondary information panels |
| Ink | `#191A17` | Main text and top title band |
| Muted ink | `#68685F` | Metadata and supporting labels |
| Army accent | `#067664` | Army-rule identification |
| Detachment accent | `#563480` | Detachment-rule identification |
| Enhancement accent | `#A0700C` | Enhancement identification |
| Rule line | `#A8A294` | Dividers and panel outlines |

### Typography

- Display: Archivo Black (existing preferred display face), with the repository's configured bold fallbacks.
- Body: Liberation Sans / Arial-compatible sans serif.
- Metadata: Liberation Mono / Consolas-compatible monospace.
- Use uppercase only for short labels and metadata; body copy stays sentence case.
- Body text must be sized for actual 4K TTS viewing, not merely to fit the card.

### Layout and spacing

- Use a consistent 8-unit spacing rhythm.
- Keep title, category label, and faction identity in fixed zones.
- Use explicit labels for conditions and effects; never rely on colour alone to communicate meaning.
- Keep body copy in short paragraphs and bullets with generous leading.
- If content does not fit at a readable size, split at a semantic boundary into separate cards instead of shrinking below the minimum body size.
- Avoid decorative borders, fake parchment distress, ornamental relic frames, and excessive iconography.

## Template specifications

### 1. Army Rules

Hierarchy:
1. Faction identity and Army Rule marker.
2. Rule title.
3. Optional short introductory summary.
4. **WHEN / CONDITION** section when the source defines a trigger or eligibility.
5. **EFFECT** section for the actual result.
6. Faction footer and source/edition metadata.

Army Rules should feel like the faction's core operating doctrine. Retain the teal kind marker and existing faction emblem.

### 2. Detachment Rules

Hierarchy:
1. Faction identity and detachment name.
2. Detachment Rule marker and detachment point cost.
3. Individual named rule title.
4. **WHEN / CONDITION** section.
5. **EFFECT** section.
6. Force-disposition chips and faction footer.

Each named rule panel remains a separate card. Keep detachment cost and force-disposition information visible without competing with the rule title.

### 3. Enhancements

Hierarchy:
1. Faction identity and detachment name.
2. Enhancement marker and points cost.
3. Enhancement title.
4. Compact tactical specification row for **ELIGIBLE UNIT**, **LEADER**, or other source restrictions.
5. **EFFECT** section.
6. Upgrade classification and faction footer.

Enhancements use a tactical equipment/specification treatment: flat paper panels, technical labels, clear point cost, and restrained ochre identification. Do not use relic pedestals, jewel motifs, magical glows, scrolls, or treasure styling.

## Prototype review checklist

- [ ] Each card is recognisable as part of the existing faction card family.
- [ ] The three card types are distinguishable at a glance.
- [ ] Conditions and effects are explicitly labelled.
- [ ] Enhancement restrictions and points are easy to find.
- [ ] Text remains readable at 2.5 × 3.5 in.
- [ ] Long rules split at semantic boundaries rather than being compressed.
- [ ] No production rendering or deck-generation behaviour changes until the prototype is approved.

> Prototype copy is illustrative layout text, not rules-accurate game content. Any costs shown in the preview are layout placeholders.

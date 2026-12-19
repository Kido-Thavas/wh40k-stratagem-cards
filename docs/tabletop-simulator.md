# Using the decks in Tabletop Simulator

A faction build can produce up to three separate decks:

| Folder | Card shape | Contents |
|---|---|---|
| decks/<faction>/stratagems/ | Portrait | Stratagems |
| decks/<faction>/rules/ | Portrait | Army rules, detachment rules, enhancements |
| decks/<faction>/special-moves/ | Landscape | Special Move Types (only for factions with these rules) |

Each deck folder contains its card sheet(s), a matching back.png, and a saved-object JSON file. PNG is the default lossless format; JPG remains an optional smaller-file setting.

## Build and publish a faction

1. Open Actions → Build faction → Run workflow in the GitHub repository.
2. Choose the faction, use 4096 for card height, select PNG for image format, and leave Include rules enabled.
3. When the workflow completes, download its artifact if you want a local copy.
4. Open the Deck publication pull request linked in the workflow run summary and merge it.

The publication pull request places the generated TTS sheets, matching backs and saved-object JSON under decks/ on the main branch. Merge it before importing the saved-object JSON: its FaceURL and BackURL point to the public raw files on main. The workflow artifact is a backup/download, not a replacement for publishing those URLs.

## Load the saved object

After the deck-publication pull request has been merged:

1. Copy the relevant faction JSON file into Documents/My Games/Tabletop Simulator/Saves/Saved Objects/.
   On macOS, use ~/Library/Tabletop Simulator/Saves/Saved Objects/.
2. In Tabletop Simulator, choose Objects → Saved Objects and spawn the deck.

The saved-object JSON is generated in TTS format. The saved-object load path has not yet been confirmed in an actual game session; use the manual route below if TTS rejects it.

## Manual import

Choose Objects → Components → Cards → Custom Deck.

For the ordinary portrait decks:
- Face: the raw URL of the faction sheet inside `decks/<faction>/stratagems/` or `decks/<faction>/rules/`, for example adeptus-custodes_01.png.
- Back: the raw URL of back.png.
- Width: 10; Height: 7.
- Set the card count to the number of cards on that sheet, using the saved-object JSON CustomDeck and ContainedObjects entries.
- Enable Back is hidden.

For a Special Move Types deck:
- Face: the raw URL of the faction special-moves sheet inside `decks/<faction>/special-moves/`, for example adeptus-custodes-special-moves_01.png.
- Back: the raw URL of the landscape deck's back.png.
- Width: 7; Height: 7.
- Set the card count to the number of special-move cards on the sheet.
- Enable Back is hidden.

Tabletop Simulator supports rectangular custom decks. Special Move Types use landscape faces (5×6 high-detail tiles, 29 cards per sheet); the back is padded to landscape without stretching. See the official Custom Deck guide: https://kb.tabletopsimulator.com/custom-content/custom-deck/.

## Sheet resolution

Sheets stay within TTS's recommended 4096 px maximum dimension, but use fewer cards per sheet to improve clarity:
- Portrait sheets use a 5×3 grid (14 cards plus the reserved slot); each card is about 819×1147 px and the sheet is 4095×3441 px.
- Landscape Special Move sheets use a 5×6 grid (29 cards plus the reserved slot); each card is about 819×585 px and the sheet is 4095×3510 px.
- Square sheets use a 5×5 grid (24 cards plus the reserved slot); each card is about 819×819 px.

The full-resolution card PNGs remain in cards/ (git-ignored). PNG sheets avoid JPEG compression artifacts. Smaller sheets mean fewer cards per sheet and more sheet images in TTS, but give each card roughly twice the pixel width compared with the previous layout.

## Detachment sorting

Stratagems, detachment rules and enhancements are filed under their detachment from the Wahapedia export. TTS sheets are ordered in the faction export's detachment order, with cards for each detachment kept together. Generated TTS card names append the detachment in brackets, so the origin remains visible when inspecting cards. Army-wide rules remain separate and appear before detachment-specific cards.

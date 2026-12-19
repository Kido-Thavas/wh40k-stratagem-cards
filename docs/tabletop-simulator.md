# Using the decks in Tabletop Simulator

A faction build can produce up to three separate decks:

| Folder | Card shape | Contents |
|---|---|---|
| decks/<faction>/ | Portrait | Stratagems |
| decks/<faction>-rules/ | Portrait | Army rules, detachment rules, enhancements |
| decks/<faction>-special-moves/ | Square | Special Move Types (only for factions with these rules) |

Each deck folder contains its card sheet(s), a matching back.jpg, and a saved-object JSON file.

## Build and publish a faction

1. Open Actions → Build faction → Run workflow in the GitHub repository.
2. Choose the faction, use 4096 for card height, and leave Include rules enabled.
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
- Face: the raw URL of the faction sheet, for example adeptus-custodes_01.jpg.
- Back: the raw URL of back.jpg.
- Width: 10; Height: 7.
- Set the card count to the number of cards on that sheet, using the saved-object JSON CustomDeck and ContainedObjects entries.
- Enable Back is hidden.

For a Special Move Types deck:
- Face: the raw URL of the faction special-moves sheet, for example adeptus-custodes-special-moves_01.jpg.
- Back: the raw URL of the square deck's back.jpg.
- Width: 7; Height: 7.
- Set the card count to the number of special-move cards on the sheet.
- Enable Back is hidden.

Tabletop Simulator supports square as well as rectangular custom decks. The special-move cards use square faces so the rule layout can follow the supplied near-square reference without shrinking the text into a portrait card. See the official Custom Deck guide: https://kb.tabletopsimulator.com/custom-content/custom-deck/.

## Sheet resolution

Sheets default to a 4096 px maximum dimension:
- Portrait sheets use a 10×7 grid; each card is about 409×573 px.
- Square special-move sheets use a 7×7 grid; each card is about 585×585 px and the complete sheet is 4095×4095 px.

The full-resolution card PNGs remain in cards/ (git-ignored). TTS uses the downscaled sheets inside decks/.

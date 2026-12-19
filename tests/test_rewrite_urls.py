import json
import tempfile
import unittest
from pathlib import Path

from scripts.rewrite_urls import rewrite_deck_urls


class RewriteDeckUrlsTests(unittest.TestCase):
    def test_rewrites_all_custom_deck_urls(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            deck_dir = root / "decks" / "necrons"
            deck_dir.mkdir(parents=True)
            deck_path = deck_dir / "necrons.tts.json"
            deck_path.write_text(json.dumps({
                "ObjectStates": [{
                    "CustomDeck": {
                        "1": {
                            "FaceURL": "https://change.me/necrons_01.jpg",
                            "BackURL": "https://change.me/back.jpg",
                        }
                    }
                }]
            }))

            updated = rewrite_deck_urls(
                root,
                "ExampleOwner",
                "example-repo",
                "main",
            )

            self.assertEqual(updated, [deck_path])
            deck = json.loads(deck_path.read_text())
            custom = deck["ObjectStates"][0]["CustomDeck"]["1"]
            prefix = (
                "https://raw.githubusercontent.com/ExampleOwner/example-repo/main"
                "/decks/necrons"
            )
            self.assertEqual(custom["FaceURL"], f"{prefix}/necrons_01.jpg")
            self.assertEqual(custom["BackURL"], f"{prefix}/back.jpg")


    def test_rewrites_nested_faction_deck_urls(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            deck_dir = root / "decks" / "adeptus-custodes" / "special-moves"
            deck_dir.mkdir(parents=True)
            deck_path = deck_dir / "adeptus-custodes-special-moves.tts.json"
            deck_path.write_text(json.dumps({
                "ObjectStates": [{
                    "CustomDeck": {
                        "1": {
                            "FaceURL": "https://change.me/adeptus-custodes-special-moves_01.png",
                            "BackURL": "https://change.me/back.png",
                        }
                    }
                }]
            }))

            updated = rewrite_deck_urls(root, "ExampleOwner", "example-repo", "main")

            self.assertEqual(updated, [deck_path])
            custom = json.loads(deck_path.read_text())["ObjectStates"][0]["CustomDeck"]["1"]
            prefix = (
                "https://raw.githubusercontent.com/ExampleOwner/example-repo/main"
                "/decks/adeptus-custodes/special-moves"
            )
            self.assertEqual(
                custom["FaceURL"],
                f"{prefix}/adeptus-custodes-special-moves_01.png",
            )
            self.assertEqual(custom["BackURL"], f"{prefix}/back.png")


if __name__ == "__main__":
    unittest.main()

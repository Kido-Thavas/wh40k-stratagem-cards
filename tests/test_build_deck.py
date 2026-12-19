import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from build_deck import build_deck, card_parts, collect_card_files, deck_layout


class DeckLayoutTests(unittest.TestCase):
    def test_portrait_layout_keeps_existing_10_by_7_geometry(self):
        layout = deck_layout("portrait", 4096)
        self.assertEqual((layout.columns, layout.rows, layout.per_sheet), (10, 7, 69))
        self.assertEqual((layout.card_width, layout.card_height), (409, 573))
        self.assertEqual((layout.sheet_width, layout.sheet_height), (4090, 4011))

    def test_square_layout_uses_7_by_7_sheet_and_square_tiles(self):
        layout = deck_layout("square", 4096)
        self.assertEqual((layout.columns, layout.rows, layout.per_sheet), (7, 7, 48))
        self.assertEqual((layout.card_width, layout.card_height), (585, 585))
        self.assertEqual((layout.sheet_width, layout.sheet_height), (4095, 4095))

    def test_special_move_root_folder_is_selected_separately(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cards_dir = Path(temp_dir) / "cards"
            special_dir = cards_dir / "special-move-types"
            army_dir = cards_dir / "army-rule"
            special_dir.mkdir(parents=True)
            army_dir.mkdir(parents=True)
            special_card = special_dir / "01_shock-disembark-move.png"
            ordinary_card = army_dir / "01_martial-katah.png"
            special_card.touch()
            ordinary_card.touch()

            files = collect_card_files(cards_dir, {"special-move-types"})
            self.assertEqual(files, [special_card])
            self.assertEqual(
                card_parts(special_card, cards_dir),
                ("", "special-move-types", special_card.name),
            )

    def test_square_special_move_deck_has_square_sheet_back_and_saved_object(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cards_dir = root / "cards" / "adeptus-custodes"
            special_dir = cards_dir / "special-move-types"
            special_dir.mkdir(parents=True)
            card_path = special_dir / "01_shock-disembark-move.png"
            Image.new("RGB", (512, 512), (235, 235, 230)).save(card_path)
            (cards_dir / "index-special-moves.json").write_text(
                json.dumps([{
                    "file": "special-move-types/01_shock-disembark-move.png",
                    "title": "Shock Disembark Move (Special Move Type)",
                }]),
                encoding="utf-8",
            )

            back_path = root / "backs" / "adeptus-custodes.png"
            back_path.parent.mkdir(parents=True)
            back = Image.new("RGB", (180, 252), (28, 24, 13))
            ImageDraw.Draw(back).ellipse((65, 90, 115, 140), fill=(230, 220, 180))
            back.save(back_path)

            output_dir = root / "decks" / "adeptus-custodes-special-moves"
            json_path = build_deck(
                "adeptus-custodes-special-moves",
                cards_dir,
                output_dir,
                back_path,
                {"special-move-types"},
                "https://raw.example/decks/adeptus-custodes-special-moves",
                sheet_width=700,
                shape="square",
            )

            with Image.open(output_dir / "adeptus-custodes-special-moves_01.jpg") as sheet:
                self.assertEqual(sheet.size, (700, 700))
            with Image.open(output_dir / "back.jpg") as square_back:
                self.assertEqual(square_back.size, (100, 100))

            saved_object = json.loads(json_path.read_text(encoding="utf-8"))["ObjectStates"][0]
            custom = saved_object["CustomDeck"]["1"]
            self.assertEqual((custom["NumWidth"], custom["NumHeight"]), (7, 7))
            self.assertEqual(custom["FaceURL"], "https://raw.example/decks/adeptus-custodes-special-moves/adeptus-custodes-special-moves_01.jpg")
            self.assertEqual(
                saved_object["ContainedObjects"][0]["Nickname"],
                "Shock Disembark Move (Special Move Type)",
            )


if __name__ == "__main__":
    unittest.main()

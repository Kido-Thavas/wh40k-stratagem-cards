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

from build_deck import build_deck, card_parts, collect_card_files, deck_layout, deck_output_directory


class DeckLayoutTests(unittest.TestCase):
    def test_all_deck_types_use_nested_faction_directories(self):
        decks_root = Path("/repo/decks")
        self.assertEqual(
            deck_output_directory("adeptus-custodes", decks_root),
            decks_root / "adeptus-custodes" / "stratagems",
        )
        self.assertEqual(
            deck_output_directory("adeptus-custodes-rules", decks_root),
            decks_root / "adeptus-custodes" / "rules",
        )
        self.assertEqual(
            deck_output_directory("adeptus-custodes-special-moves", decks_root),
            decks_root / "adeptus-custodes" / "special-moves",
        )
    def test_portrait_layout_preserves_proven_10_by_7_stratagem_sheet(self):
        layout = deck_layout("portrait", 4096)
        self.assertEqual((layout.columns, layout.rows, layout.per_sheet), (10, 7, 69))
        self.assertEqual((layout.card_width, layout.card_height), (409, 573))
        self.assertEqual((layout.sheet_width, layout.sheet_height), (4090, 4011))

    def test_square_layout_uses_high_detail_5_by_5_sheet(self):
        layout = deck_layout("square", 4096)
        self.assertEqual((layout.columns, layout.rows, layout.per_sheet), (5, 5, 24))
        self.assertEqual((layout.card_width, layout.card_height), (819, 819))
        self.assertEqual((layout.sheet_width, layout.sheet_height), (4095, 4095))

    def test_landscape_cards_use_landscape_texture_cells_for_sideways_tts_cards(self):
        layout = deck_layout("landscape", 4096)
        self.assertEqual((layout.columns, layout.rows, layout.per_sheet), (5, 6, 29))
        self.assertEqual((layout.card_width, layout.card_height), (819, 585))
        self.assertEqual((layout.sheet_width, layout.sheet_height), (4095, 3510))

    def test_single_landscape_card_uses_a_full_size_one_by_one_sheet(self):
        layout = deck_layout("landscape", 4096, card_count=1)
        self.assertEqual((layout.columns, layout.rows, layout.per_sheet), (1, 1, 1))
        self.assertEqual((layout.card_width, layout.card_height), (4096, 2926))
        self.assertEqual((layout.sheet_width, layout.sheet_height), (4096, 2926))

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

    def test_landscape_special_move_deck_has_landscape_sheet_back_and_saved_object(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cards_dir = root / "cards" / "adeptus-custodes"
            special_dir = cards_dir / "special-move-types"
            special_dir.mkdir(parents=True)
            card_path = special_dir / "01_shock-disembark-move.png"
            landscape_card = Image.new("RGB", (252, 180), (235, 235, 230))
            ImageDraw.Draw(landscape_card).rectangle((0, 0, 35, 35), fill=(255, 0, 0))
            landscape_card.save(card_path)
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
                shape="landscape",
            )

            with Image.open(output_dir / "adeptus-custodes-special-moves_01.png") as sheet:
                self.assertEqual(sheet.size, (700, 500))
                # The landscape source stays landscape and is not rotated.
                self.assertEqual(sheet.getpixel((5, 5)), (255, 0, 0))
            with Image.open(output_dir / "back.png") as landscape_back:
                self.assertEqual(landscape_back.size, (700, 500))

            saved_object = json.loads(json_path.read_text(encoding="utf-8"))["ObjectStates"][0]
            self.assertEqual(saved_object["Name"], "CardCustom")
            self.assertEqual(saved_object["Nickname"], "Shock Disembark Move (Special Move Type)")
            self.assertEqual(saved_object["CardID"], 100)
            self.assertTrue(saved_object["SidewaysCard"])
            self.assertEqual(saved_object["Transform"]["rotY"], 180)
            custom = saved_object["CustomDeck"]["1"]
            self.assertEqual((custom["NumWidth"], custom["NumHeight"]), (1, 1))
            self.assertEqual(custom["FaceURL"], "https://raw.example/decks/adeptus-custodes-special-moves/adeptus-custodes-special-moves_01.png")


    def test_multiple_landscape_cards_use_shared_grid_and_landscape_deck_orientation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cards_dir = root / "cards" / "test-faction"
            special_dir = cards_dir / "special-move-types"
            special_dir.mkdir(parents=True)
            for index in range(2):
                Image.new("RGB", (252, 180), (80 + index * 40, 40, 40)).save(
                    special_dir / f"{index + 1:02d}_move-{index + 1}.png"
                )
            back_path = root / "backs" / "test-faction.png"
            back_path.parent.mkdir(parents=True)
            Image.new("RGB", (180, 252), (28, 24, 13)).save(back_path)

            output_dir = root / "decks" / "test-faction-special-moves"
            json_path = build_deck(
                "test-faction-special-moves", cards_dir, output_dir, back_path,
                {"special-move-types"}, "https://raw.example/decks/test-faction",
                sheet_width=700, shape="landscape",
            )

            with Image.open(output_dir / "test-faction-special-moves_01.png") as sheet:
                self.assertEqual(sheet.size, (700, 600))
            with Image.open(output_dir / "back.png") as back:
                self.assertEqual(back.size, (140, 100))

            saved = json.loads(json_path.read_text(encoding="utf-8"))["ObjectStates"][0]
            self.assertEqual(saved["Name"], "DeckCustom")
            self.assertTrue(saved["SidewaysCard"])
            self.assertEqual(saved["Transform"]["rotY"], 180)
            self.assertEqual(len(saved["ContainedObjects"]), 2)
            self.assertEqual(
                (saved["CustomDeck"]["1"]["NumWidth"], saved["CustomDeck"]["1"]["NumHeight"]),
                (5, 6),
            )

    def test_collect_card_files_uses_explicit_detachment_order(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cards_dir = Path(temp_dir) / "cards"
            zulu = cards_dir / "zulu-force" / "stratagems" / "01_alpha.png"
            alpha = cards_dir / "alpha-force" / "stratagems" / "01_zulu.png"
            zulu.parent.mkdir(parents=True)
            alpha.parent.mkdir(parents=True)
            zulu.touch()
            alpha.touch()

            files = collect_card_files(
                cards_dir,
                {"stratagems"},
                detachment_order={"zulu-force": 0, "alpha-force": 1},
            )
            self.assertEqual(files, [zulu, alpha])

    def test_stratagem_sheet_restores_full_title_from_index_before_packing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cards_dir = root / "cards" / "test-faction"
            card_path = cards_dir / "test-detachment" / "stratagems" / "01_inescapable_vengeance.png"
            card_path.parent.mkdir(parents=True)
            source = Image.new("RGB", (180, 252), (220, 220, 210))
            draw = ImageDraw.Draw(source)
            draw.rectangle((0, 0, 150, 27), fill=(5, 5, 5))
            draw.text((8, 7), "INESCAPABLE VENGEAN...", fill=(255, 255, 255))
            source.save(card_path)
            relative = "test-detachment/stratagems/01_inescapable_vengeance.png"
            (cards_dir / "index.json").write_text(
                json.dumps([{"file": relative, "title": "INESCAPABLE VENGEANCE"}]),
                encoding="utf-8",
            )

            back_path = root / "backs" / "test-faction.png"
            back_path.parent.mkdir(parents=True)
            Image.new("RGB", (180, 252), (28, 24, 13)).save(back_path)

            output_dir = root / "decks" / "test-faction"
            build_deck(
                "test-faction", cards_dir, output_dir, back_path,
                {"stratagems"}, "https://raw.example/decks/test-faction",
                sheet_width=1800,
            )

            with Image.open(output_dir / "test-faction_01.png") as sheet:
                title_bar = sheet.crop((0, 12, 150, 24))
                restored_text_pixels = sum(
                    1 for red, green, blue in title_bar.getdata()
                    if green > red + 5 and green > blue + 5
                )
                self.assertGreater(restored_text_pixels, 0)


    def test_build_deck_defaults_to_lossless_png_and_labels_detachments(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cards_dir = root / "cards" / "test-faction"
            zulu_card = cards_dir / "zulu-force" / "stratagems" / "01_zulu.png"
            alpha_card = cards_dir / "alpha-force" / "stratagems" / "01_alpha.png"
            zulu_card.parent.mkdir(parents=True)
            alpha_card.parent.mkdir(parents=True)
            Image.new("RGB", (32, 48), (220, 20, 20)).save(zulu_card)
            Image.new("RGB", (32, 48), (20, 220, 20)).save(alpha_card)
            (cards_dir / "index.json").write_text(
                json.dumps([
                    {"file": "zulu-force/stratagems/01_zulu.png", "title": "Zulu Card", "detachment_name": "Zulu Force"},
                    {"file": "alpha-force/stratagems/01_alpha.png", "title": "Alpha Card", "detachment_name": "Alpha Force"},
                ]),
                encoding="utf-8",
            )

            back_path = root / "backs" / "test-faction.png"
            back_path.parent.mkdir(parents=True)
            Image.new("RGB", (180, 252), (28, 24, 13)).save(back_path)

            output_dir = root / "decks" / "test-faction"
            output_dir.mkdir(parents=True)
            Image.new("RGB", (80, 80), (0, 0, 0)).save(output_dir / "test-faction_01.jpg")
            Image.new("RGB", (80, 80), (0, 0, 0)).save(output_dir / "back.jpg")
            (output_dir / "test-faction.tts.json").write_text("stale", encoding="utf-8")
            json_path = build_deck(
                "test-faction",
                cards_dir,
                output_dir,
                back_path,
                {"stratagems"},
                "https://raw.example/decks/test-faction",
                sheet_width=700,
                detachment_order={"zulu-force": 0, "alpha-force": 1},
            )

            sheet_path = output_dir / "test-faction_01.png"
            self.assertTrue(sheet_path.is_file())
            with Image.open(sheet_path) as sheet:
                self.assertEqual(sheet.format, "PNG")
                self.assertEqual(sheet.size, (700, 686))
            self.assertTrue((output_dir / "back.png").is_file())
            self.assertFalse((output_dir / "test-faction_01.jpg").exists())
            self.assertFalse((output_dir / "back.jpg").exists())

            saved_object = json.loads(json_path.read_text(encoding="utf-8"))["ObjectStates"][0]
            self.assertEqual(
                [card["Nickname"] for card in saved_object["ContainedObjects"]],
                ["Zulu Card [Zulu Force]", "Alpha Card [Alpha Force]"],
            )
            self.assertTrue(
                saved_object["CustomDeck"]["1"]["FaceURL"].endswith("test-faction_01.png")
            )


if __name__ == "__main__":
    unittest.main()

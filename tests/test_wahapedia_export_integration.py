import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from make_rules_cards import rd
from special_move_cards import extract_rule_panels, parse_special_move_types


class WahapediaExportIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.abilities = rd("Abilities")
        cls.detachment_abilities = rd("Detachment_abilities")
        cls.detachments = rd("Detachments")
        cls.enhancements = rd("Enhancements")
        cls.factions = rd("Factions")

    def test_all_five_export_tables_are_loaded(self):
        self.assertGreater(len(self.abilities), 50)
        self.assertGreater(len(self.detachment_abilities), 100)
        self.assertGreater(len(self.detachments), 100)
        self.assertGreater(len(self.enhancements), 500)
        self.assertGreater(len(self.factions), 20)

    def test_custodes_martial_katah_contains_all_six_panels(self):
        ability = next(
            row for row in self.abilities
            if row["faction_id"] == "AC" and row["name"] == "Martial Ka’tah"
        )
        _intro, panels = extract_rule_panels(ability["description"])
        self.assertEqual(
            [panel.title for panel in panels],
            ["CONSERVAI", "CALISTUS", "SALVUS", "DACATARAI", "KAPTARIS", "RENDAX"],
        )

    def test_special_move_types_parse_for_all_three_factions(self):
        expected = {
            "ORK": ["PULSE JET MOVE", "ASSAULT DISEMBARK MOVE"],
            "SM": ["SHOCK DISEMBARK MOVE", "ASSAULT DISEMBARK MOVE"],
            "AC": ["SHOCK DISEMBARK MOVE"],
        }
        for faction_id, names in expected.items():
            with self.subTest(faction=faction_id):
                ability = next(
                    row for row in self.abilities
                    if row["faction_id"] == faction_id
                    and row["name"] == "Special Move Types"
                )
                _intro, moves = parse_special_move_types(ability["description"])
                self.assertEqual([move.title for move in moves], names)

    def test_multiline_deathwatch_detachment_keeps_legend_and_following_fields(self):
        ability = next(
            row for row in self.detachment_abilities
            if row["faction_id"] == "SM" and row["name"] == "Mission Tactics"
        )
        self.assertIn("PURGATUS TACTICS", ability["legend"])
        self.assertIn("Purgatus Tactics", ability["description"])
        self.assertEqual(ability["detachment"], "Black Spear Task Force")
        self.assertEqual(ability["detachment_id"], "000000808")


if __name__ == "__main__":
    unittest.main()

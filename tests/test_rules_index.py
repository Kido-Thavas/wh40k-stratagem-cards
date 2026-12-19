import unittest
from pathlib import Path

from scripts.rules_index import index_rendered_files


class RuleIndexTests(unittest.TestCase):
    def test_indexes_both_halves_of_a_split_rule_card(self):
        entries = index_rendered_files(
            Path("cards/necrons"),
            [
                Path("cards/necrons/annihilation-legion/detachment-rule/01_rule_1.png"),
                Path("cards/necrons/annihilation-legion/detachment-rule/01_rule_2.png"),
            ],
            kind="detachment",
            title="The Rule",
            context="Detachment Rule – Annihilation Legion",
        )
        self.assertEqual(
            [entry["file"] for entry in entries],
            [
                "annihilation-legion/detachment-rule/01_rule_1.png",
                "annihilation-legion/detachment-rule/01_rule_2.png",
            ],
        )
        self.assertEqual(entries[0]["title"], "The Rule (Part 1/2)")
        self.assertEqual(entries[1]["title"], "The Rule (Part 2/2)")
        self.assertEqual(entries[0]["detachment_name"], "Annihilation Legion")
        self.assertEqual(entries[1]["detachment_name"], "Annihilation Legion")

    def test_indexes_single_card_without_part_suffix(self):
        entries = index_rendered_files(
            "cards/adeptus-custodes",
            ["cards/adeptus-custodes/army-rule/01_conservai.png"],
            kind="army",
            title="Conservai",
            context="Army Rule – Martial Ka'tah",
        )
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["title"], "Conservai")


if __name__ == "__main__":
    unittest.main()

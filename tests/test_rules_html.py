import unittest

from scripts.rules_lib import html_to_blocks


class RulesHtmlLayoutTests(unittest.TestCase):
    def test_html_heading_ends_its_own_block(self):
        blocks = html_to_blocks(
            "<p>Choose one doctrine.</p>"
            "<h4>ASSAULT DOCTRINE</h4>"
            "When selected to advance, this unit remains eligible to charge."
            "<h4>DEVASTATOR DOCTRINE</h4>"
            "This unit's ranged attacks have Assault."
        )
        self.assertEqual(blocks[0], "Choose one doctrine.")
        self.assertEqual(blocks[1], "ASSAULT DOCTRINE")
        self.assertIn("eligible to charge.", blocks[2])
        self.assertEqual(blocks[3], "DEVASTATOR DOCTRINE")
        self.assertIn("ranged attacks have Assault.", blocks[4])


if __name__ == "__main__":
    unittest.main()

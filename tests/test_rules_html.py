from pathlib import Path
from unittest.mock import patch
import unittest

from PIL import Image

from scripts.rules_lib import build, html_to_blocks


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

    def test_named_panels_and_section_labels_remain_bold(self):
        blocks = html_to_blocks(
            '<div class="str11Name">Martial Ka’tah</div>'
            '<span class="hi_custom">CHOOSE ONE:</span>'
            '<p>$FAQ$Starting Strength is reduced.</p>'
        )
        self.assertIn("**Martial Ka’tah**", blocks)
        self.assertIn("**CHOOSE ONE:**", blocks)
        self.assertIn("**Starting Strength** is reduced.", blocks)
        self.assertTrue(all("$FAQ$" not in block for block in blocks))

    def test_long_rules_split_into_multiple_cards_without_dangling_leadin(self):
        blocks = [
            "CHOOSE ONE:",
            "First effect " + "x" * 60,
            "Second effect " + "x" * 60,
            "Third effect " + "x" * 60,
            "Fourth effect " + "x" * 60,
        ]
        def measure(_draw, content, _legend, _height, _width, _scale, _has_legend):
            return sum(len(block) for block in content)

        with patch("scripts.rules_lib.text_end", side_effect=measure), patch(
            "scripts.rules_lib.draw_card"
        ) as draw:
            outputs, _ = build(
                Image.new("RGB", (100, 100)),
                "army", "Title", "subtitle", "", "", Path("card.png"),
                ("ARMY", ""), extra=blocks, H=100,
            )

        pages = [call.args[5] for call in draw.call_args_list]
        self.assertGreaterEqual(len(outputs), 3)
        self.assertEqual([block for page in pages for block in page], blocks)
        self.assertFalse(any(page[-1].endswith(":") for page in pages[:-1]))


if __name__ == "__main__":
    unittest.main()

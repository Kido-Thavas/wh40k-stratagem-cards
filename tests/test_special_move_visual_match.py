import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.special_move_cards import parse_special_move_types, render_special_move_card


REFERENCE_MOVE = '''
<p>The following are special <span class="kwb">move types</span> that certain or all of your units are eligible to make.</p>
<div class="str11Wrap">
<div class="str11BodyWrap"><div class="str11HeadBlock str11Name">SHOCK DISEMBARK MOVE<span class="h_number">18.07</span></div></div>
<div class="str11BodyWrap"><div class="str11TextWrap"><div class="str11Text">
<div class="strGreyBg"><b>SET-UP DISTANCE:</b> 3"</div><div class="str11Line"></div>
<b>ELIGIBLE IF:</b><br><ul><li>Embarked within a <a href="#transport"><span class="kwb kwbu">TRANSPORT</span></a> on the battlefield</li><li>Did not embark within that <span class="kwb">TRANSPORT</span> this phase</li></ul>
<div class="str11Line"></div><b>EFFECT:</b> Set up as described in Set Up (<span class="kwn"><a href="#setup">03.02</a></span>).<br>
<div class="str11Line"></div><b>WHILE MOVING:</b> Set up each model wholly within the <b>set-up distance</b> of that <span class="kwb">TRANSPORT</span>.<br>
<div class="str11Line"></div><b>AFTER MOVING:</b> Your unit is not <b><a href="#charge"><span class="kwb">eligible to declare a charge</span></a></b> until the end of the turn.
</div></div><div class="str11Bg str11AMoveBg"><div class="str11Icon str11AMove"></div></div></div>
</div>
'''


class SpecialMoveVisualMatchTests(unittest.TestCase):
    def test_reference_emphasis_is_preserved_for_move_keywords_and_links(self):
        _intro, moves = parse_special_move_types(REFERENCE_MOVE)
        text = " ".join(block for _, parts in moves[0].sections for block in parts)
        self.assertIn("[[TRANSPORT]]", text)
        self.assertIn("03.02", text)
        self.assertIn("[[", text)
        self.assertIn("[[eligible to declare a charge]]", text)

    def test_header_has_dark_top_margin_and_beveled_upper_right(self):
        _intro, moves = parse_special_move_types(REFERENCE_MOVE)
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "move.png"
            render_special_move_card(moves[0], path, height=700)
            image = Image.open(path).convert("RGB")
            # The reference has a dark page margin above the teal, clipped banner.
            self.assertEqual(image.getpixel((10, 4)), (41, 41, 41))
            self.assertEqual(image.getpixel((image.width - 5, 15)), (41, 41, 41))
            self.assertNotEqual(image.getpixel((30, 30)), (41, 41, 41))

    def test_body_uses_distinct_dark_panel_and_right_maroon_icon_rail(self):
        _intro, moves = parse_special_move_types(REFERENCE_MOVE)
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "move.png"
            render_special_move_card(moves[0], path, height=700)
            image = Image.open(path).convert("RGB")
            body_y = int(image.height * 0.355)
            self.assertEqual(image.getpixel((10, body_y + 100)), (40, 40, 40))
            rail_pixel = image.getpixel((image.width - 6, body_y + 100))
            self.assertGreater(rail_pixel[0], rail_pixel[1])
            self.assertGreater(rail_pixel[0], rail_pixel[2])


if __name__ == "__main__":
    unittest.main()

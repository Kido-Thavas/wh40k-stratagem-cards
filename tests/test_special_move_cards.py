import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.special_move_cards import (
    extract_rule_panels,
    parse_special_move_types,
    render_special_move_card,
)
from scripts.wahapedia_csv import read_pipe_csv_text


SHOCK_MOVE = '''
<p>The following are special move types that certain or all of your units are eligible to make.</p>
<a id="SHOCK-DISEMBARK-MOVE"></a>
<div class="str11Wrap">
 <div class="str11BodyWrap">
  <div class="str11HeadBlock str11Name">SHOCK DISEMBARK MOVE<span class="h_number">18.07</span></div>
 </div>
 <div class="str11BodyWrap">
  <div class="str11TextWrap">
   <div class="str11Text"><div class="strGreyBg"><b>SET-UP DISTANCE:</b> 3&quot;</div><div class="str11Line"></div><b>ELIGIBLE IF:</b><br><ul><li>Embarked within a <span class="kwb">TRANSPORT</span> on the battlefield</li><li>Did not embark within that <span class="kwb">TRANSPORT</span> this phase</li></ul><div class="str11Line"></div><b>EFFECT:</b> Set up as described in Set Up (03.02).<br><div class="str11Line"></div><b>WHILE MOVING:</b> Set up each model wholly within the set-up distance of that <span class="kwb">TRANSPORT</span>.<br><div class="str11Line"></div><b>AFTER MOVING:</b> Your unit is not eligible to declare a charge until the end of the turn.</div>
  </div>
  <div class="str11Bg str11AMoveBg"><div class="str11Icon str11AMove"></div></div>
 </div>
</div>
'''

KATAH = '''
<div class="Columns2">At the start of your Command phase, friendly Adeptus Custodes units with this ability are readied.</div>
<div class="str11Wrap"><div class="str11HeadBlock str11Name">CONSERVAI</div><div class="str11Text"><b>WHEN:</b> Command phase<br><b>TARGET:</b> One friendly readied unit<br><b>EFFECT:</b> Eligible to start an action.</div><div class="str11Bg str11AShootBg"></div></div>
<div class="str11Wrap"><div class="str11HeadBlock str11Name">CALISTUS</div><div class="str11Text"><b>WHEN:</b> Movement phase<br><b>TARGET:</b> One friendly readied unit<br><b>EFFECT:</b> Move through all models.</div><div class="str11Bg str11AShootBg"></div></div>
<div class="str11Wrap"><div class="str11HeadBlock str11Name">SALVUS</div><div class="str11Text"><b>WHEN:</b> Shooting phase<br><b>TARGET:</b> One friendly readied unit<br><b>EFFECT:</b> Improve ranged attacks.</div><div class="str11Bg str11AShootBg"></div></div>
<div class="str11Wrap"><div class="str11HeadBlock str11Name">DACATARAI</div><div class="str11Text"><b>WHEN:</b> Fight phase<br><b>TARGET:</b> One friendly readied unit<br><b>EFFECT:</b> Re-roll hit rolls.</div><div class="str11Bg str11AShootBg"></div></div>
<div class="str11Wrap"><div class="str11HeadBlock str11Name">KAPTARIS</div><div class="str11Text"><b>WHEN:</b> Fight phase<br><b>TARGET:</b> One friendly readied unit<br><b>EFFECT:</b> Reduce enemy hit rolls.</div><div class="str11Bg str11AShootBg"></div></div>
<div class="str11Wrap"><div class="str11HeadBlock str11Name">RENDAX</div><div class="str11Text"><b>WHEN:</b> Fight phase<br><b>TARGET:</b> One friendly readied unit<br><b>EFFECT:</b> Melee attacks gain an ability.</div><div class="str11Bg str11AShootBg"></div></div>
'''


class SpecialMoveParsingTests(unittest.TestCase):
    def test_shock_disembark_move_preserves_sections_and_rule_number(self):
        intro, moves = parse_special_move_types(SHOCK_MOVE)
        self.assertIn("The following are special move types", " ".join(intro))
        self.assertEqual(len(moves), 1)
        move = moves[0]
        self.assertEqual(move.title, "SHOCK DISEMBARK MOVE")
        self.assertEqual(move.number, "18.07")
        labels = [label for label, _ in move.sections]
        self.assertEqual(labels, ["SET-UP DISTANCE", "ELIGIBLE IF", "EFFECT", "WHILE MOVING", "AFTER MOVING"])
        eligible = dict(move.sections)["ELIGIBLE IF"]
        self.assertEqual(len(eligible), 2)
        self.assertIn("[[TRANSPORT]]", eligible[0])

    def test_actual_wahapedia_special_move_export_survives_csv_import(self):
        export = (
            "id|name|legend|faction_id|description|\n"
            '000011232|Special Move Types||AC|The following are special move types that certain or all of your units are eligible to make.<br><br><a id="SHOCK-DISEMBARK-MOVE" name="SHOCK-DISEMBARK-MOVE"></a><div class=" BreakInsideAvoid">\n'
            '<div class="str11Wrap">\n'
            '<div class="str11BodyWrap">\n'
            '\t<div class="str11HeadBlock str11Name">SHOCK DISEMBARK MOVE<span class="h_number">18.07</span></div>\n'
            '</div>\n'
            '<div class="str11BodyWrap">\n'
            '\t<div class="str11TextWrap">\n'
            '\t\t<div class="str11Text"><div class="strGreyBg"><b>SET-UP DISTANCE:</b> 3"</div><div class="str11Line"></div><b>ELIGIBLE IF:</b><br><ul><li>Embarked within a <a href="/wh40k11ed/the-rules/core-rules/#Transports"><span class="kwb kwbu">TRANSPORT</span></a> on the battlefield</li><li>Did not embark within that <span class="kwb">TRANSPORT</span> this phase</li></ul><div class="str11Line"></div><b>EFFECT:</b> Set up as described in Set Up (<span class="kwn"><a href="/wh40k11ed/the-rules/core-rules/#Set-Up">03.02</a></span>).<br><div class="str11Line"></div><b>WHILE MOVING:</b> Set up each model wholly within the <b>set-up distance</b> of that <span class="kwb">TRANSPORT</span>.<br><div class="str11Line"></div><b>AFTER MOVING:</b> Your unit is not <b><a href="/wh40k11ed/the-rules/core-rules/#2.-Charge-Step">eligible to declare a charge</a></b> until the end of the turn.</div>\n'
            '\t</div>\n'
            '\t<div class="str11Bg str11AMoveBg"><div class="str11Icon str11AMove"></div></div>\n'
            '</div>\n'
            '</div></div>|\n'
        )
        row = read_pipe_csv_text(export, source="Abilities.csv")[0]
        _intro, moves = parse_special_move_types(row["description"])
        self.assertEqual(len(moves), 1)
        self.assertEqual(moves[0].title, "SHOCK DISEMBARK MOVE")
        self.assertEqual(moves[0].number, "18.07")
        self.assertEqual(
            [label for label, _ in moves[0].sections],
            ["SET-UP DISTANCE", "ELIGIBLE IF", "EFFECT", "WHILE MOVING", "AFTER MOVING"],
        )

    def test_named_rule_panels_split_martial_katah_without_losing_leadin(self):
        intro, panels = extract_rule_panels(KATAH)
        self.assertIn("Command phase", intro)
        self.assertEqual(
            [panel.title for panel in panels],
            ["CONSERVAI", "CALISTUS", "SALVUS", "DACATARAI", "KAPTARIS", "RENDAX"],
        )
        self.assertIn("WHEN", " ".join(panels[0].blocks))
        self.assertIn("EFFECT", " ".join(panels[1].blocks))

    def test_special_move_renderer_draws_the_shared_intro_above_rule_sections(self):
        _intro, moves = parse_special_move_types(SHOCK_MOVE)
        self.assertTrue(moves[0].intro)
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "special-move.png"
            render_special_move_card(moves[0], output, height=1024)
            with Image.open(output) as image:
                body_top = round(image.height * 0.128)
                intro_region = image.crop((
                    10, body_top + 3,
                    round(image.width * 0.82) - 5,
                    round(image.height * 0.24),
                ))
                self.assertTrue(
                    any(pixel != (40, 40, 40) for pixel in intro_region.getdata()),
                    "the shared Special Move introduction should be visible in the card body",
                )

    def test_special_move_renderer_writes_landscape_tts_card_png(self):
        _intro, moves = parse_special_move_types(SHOCK_MOVE)
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "special-move.png"
            render_special_move_card(moves[0], output, height=1024)
            with Image.open(output) as image:
                self.assertEqual(image.size, (1434, 1024))
                self.assertEqual(image.format, "PNG")


if __name__ == "__main__":
    unittest.main()

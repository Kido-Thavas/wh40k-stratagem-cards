import unittest

from scripts.wahapedia_csv import read_pipe_csv_text


class WahapediaMultilineCsvTests(unittest.TestCase):
    def test_keeps_multiline_html_inside_last_description_field(self):
        text = (
            "id|name|legend|faction_id|description|\n"
            "000000001|Martial Ka'tah|Legend|AC|<div class=\"intro\">Ready</div>\n"
            "<div class=\"str11Wrap\">\n"
            "<div class=\"str11HeadBlock str11Name\">CONSERVAI</div>\n"
            "<div class=\"str11Text\">WHEN: Command phase</div>\n"
            "</div>|\n"
            "000000002|Next Rule|A second record|AC|Description|\n"
        )
        rows = read_pipe_csv_text(text)
        self.assertEqual(len(rows), 2)
        self.assertIn("CONSERVAI", rows[0]["description"])
        self.assertIn("\n<div class=\"str11Wrap\">", rows[0]["description"])
        self.assertEqual(rows[1]["name"], "Next Rule")

    def test_keeps_multiline_legend_and_correctly_reads_later_columns(self):
        text = (
            "id|faction_id|name|legend|description|detachment|detachment_id|\n"
            "000000001|SM|Mission Tactics|Legend paragraph one\n"
            "\nLegend paragraph two|<b>Furor Tactics:</b> Effect text|Black Spear Task Force|000000002|\n"
        )
        row = read_pipe_csv_text(text)[0]
        self.assertIn("Legend paragraph one", row["legend"])
        self.assertIn("Legend paragraph two", row["legend"])
        self.assertEqual(row["description"], "<b>Furor Tactics:</b> Effect text")
        self.assertEqual(row["detachment"], "Black Spear Task Force")
        self.assertEqual(row["detachment_id"], "000000002")

    def test_rejects_malformed_field_counts_with_record_id(self):
        text = "id|name|description\n000000001|One|A|B\n"
        with self.assertRaisesRegex(ValueError, "000000001.*expected 3 fields, got 4"):
            read_pipe_csv_text(text, source="Broken.csv")


if __name__ == "__main__":
    unittest.main()

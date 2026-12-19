import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from extract_cards import pick, norm, title_lines


class StratagemTitleLayoutTests(unittest.TestCase):
    def test_long_title_wraps_at_word_boundaries_without_truncation(self):
        from PIL import ImageFont

        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 140)
        title = "INESCAPABLE VENGEANCE"
        lines = title_lines(title, font, max_width=1220)

        self.assertEqual(lines, ["INESCAPABLE", "VENGEANCE"])
        self.assertEqual(" ".join(lines), title)
        self.assertTrue(all(font.getlength(line) <= 1220 for line in lines))


class StratagemDetachmentMatchingTests(unittest.TestCase):
    def test_duplicate_card_names_are_assigned_in_export_detachment_order(self):
        title = "SWIFT AS THE EAGLE"
        names = [
            ("guardians-of-the-throne", "Guardians of the Throne", norm(title), title),
            ("honoured-companions", "Honoured Companions", norm(title), title),
        ]
        used = set()

        first = pick(title, names, used)
        second = pick(title, names, used)

        self.assertEqual(first, ("guardians-of-the-throne", "Guardians of the Throne", title))
        self.assertEqual(second, ("honoured-companions", "Honoured Companions", title))

    def test_unmatched_card_returns_three_empty_values(self):
        self.assertEqual(pick("NOT IN EXPORT", [], set()), (None, None, None))
        self.assertEqual(pick("", [], set()), (None, None, None))


if __name__ == "__main__":
    unittest.main()

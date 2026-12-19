import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from extract_cards import pick, norm, title_font_size


class StratagemTitleLayoutTests(unittest.TestCase):
    def test_long_title_shrinks_to_fit_without_truncation(self):
        from PIL import ImageFont

        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 140)
        title = "INESCAPABLE VENGEANCE"
        size = title_font_size(title, font, max_width=1220, min_size=70)

        fitted = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
        self.assertLessEqual(fitted.getlength(title), 1220)
        self.assertLess(size, 140)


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

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from extract_cards import pick, norm, title_lines, restore_title, title_needs_repair


class StratagemTitleLayoutTests(unittest.TestCase):
    def test_title_repair_stays_inside_the_original_title_bar(self):
        from PIL import Image

        original = (40, 40, 40)
        image = Image.new("RGB", (1800, 2520), original)
        restore_title(image, "INESCAPABLE VENGEANCE")

        bar_height = round(27 * image.height / 252)
        bar_width = round(150 * image.width / 180)
        self.assertEqual(image.getpixel((5, bar_height - 1)), (5, 5, 5))
        self.assertEqual(image.getpixel((5, bar_height + 1)), original)
        self.assertEqual(image.getpixel((bar_width + 1, 20)), original)
        colors = {color for _, color in image.getcolors(maxcolors=5_000_000)}
        self.assertIn((220, 236, 210), colors)

    def test_detects_visual_title_overflow_when_pdf_text_is_not_truncated(self):
        from PIL import Image

        image = Image.new("RGB", (2926, 4096), (40, 40, 40))
        full_title = "INESCAPABLE VENGEANCE"

        self.assertTrue(title_needs_repair(image, full_title, full_title))
        self.assertFalse(title_needs_repair(image, "SHORT TITLE", "SHORT TITLE"))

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

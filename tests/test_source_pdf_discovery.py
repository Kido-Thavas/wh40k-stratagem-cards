import tempfile
import unittest
from pathlib import Path

from scripts.common import find_source_pdf


class FindSourcePdfTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.faction = {"group": "Imperium", "slug": "adeptus-custodes"}
        self.source_dir = self.root / "sources" / "imperium" / "adeptus-custodes"
        self.source_dir.mkdir(parents=True)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_prefers_slug_named_pdf(self):
        preferred = self.source_dir / "adeptus-custodes.pdf"
        preferred.touch()
        (self.source_dir / "Adeptus Custodes.pdf").touch()

        self.assertEqual(find_source_pdf(self.faction, self.root), preferred)

    def test_finds_single_pdf_with_human_readable_name(self):
        named_pdf = self.source_dir / "Adeptus Custodes.pdf"
        named_pdf.touch()

        self.assertEqual(find_source_pdf(self.faction, self.root), named_pdf)

    def test_reports_ambiguous_pdfs(self):
        (self.source_dir / "custodes-a.pdf").touch()
        (self.source_dir / "custodes-b.pdf").touch()

        with self.assertRaisesRegex(ValueError, "multiple faction PDFs"):
            find_source_pdf(self.faction, self.root)


if __name__ == "__main__":
    unittest.main()

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from build_faction import cleanup_legacy_deck_layout


class NestedFactionDeckMigrationTests(unittest.TestCase):
    def test_cleanup_removes_old_root_sheets_and_legacy_sibling_decks(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            decks_root = Path(temp_dir) / "decks"
            faction_dir = decks_root / "adeptus-custodes"
            faction_dir.mkdir(parents=True)
            (faction_dir / "adeptus-custodes_01.jpg").write_bytes(b"old")
            (faction_dir / "back.jpg").write_bytes(b"old")
            (faction_dir / "adeptus-custodes.tts.json").write_text("{}", encoding="utf-8")
            (faction_dir / ".gitkeep").touch()
            (faction_dir / "stratagems").mkdir()

            rules_dir = decks_root / "adeptus-custodes-rules"
            moves_dir = decks_root / "adeptus-custodes-special-moves"
            rules_dir.mkdir()
            moves_dir.mkdir()
            (rules_dir / "old.json").write_text("{}", encoding="utf-8")
            (moves_dir / "old.json").write_text("{}", encoding="utf-8")

            cleanup_legacy_deck_layout(
                "adeptus-custodes",
                stratagems_built=True,
                rules_built=True,
                decks_root=decks_root,
            )

            self.assertEqual(
                {path.name for path in faction_dir.iterdir()},
                {".gitkeep", "stratagems"},
            )
            self.assertFalse(rules_dir.exists())
            self.assertFalse(moves_dir.exists())

    def test_no_rules_build_preserves_previous_rules_decks(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            decks_root = Path(temp_dir) / "decks"
            faction_dir = decks_root / "adeptus-custodes"
            faction_dir.mkdir(parents=True)
            (faction_dir / "adeptus-custodes_01.jpg").write_bytes(b"old")
            legacy_rules = decks_root / "adeptus-custodes-rules"
            legacy_rules.mkdir(parents=True)
            (legacy_rules / "old.json").write_text("{}", encoding="utf-8")

            cleanup_legacy_deck_layout(
                "adeptus-custodes",
                stratagems_built=True,
                rules_built=False,
                decks_root=decks_root,
            )

            self.assertFalse((faction_dir / "adeptus-custodes_01.jpg").exists())
            self.assertTrue((legacy_rules / "old.json").is_file())


if __name__ == "__main__":
    unittest.main()

import json
import unittest
from pathlib import Path

from scripts.common import ROOT, load_factions, slugify


class RepositoryDataTests(unittest.TestCase):
    def test_all_json_files_are_valid(self):
        invalid = []
        for path in Path(ROOT).rglob("*.json"):
            if ".git" not in path.parts:
                try:
                    json.loads(path.read_text())
                except json.JSONDecodeError as exc:
                    invalid.append(f"{path}: {exc}")
        self.assertEqual(invalid, [])

    def test_faction_and_detachment_slugs_are_unique(self):
        factions = load_factions()
        faction_slugs = [faction["slug"] for faction in factions]
        self.assertEqual(len(faction_slugs), len(set(faction_slugs)))

        for faction in factions:
            detachments = faction.get("detachments", [])
            detachment_slugs = [detachment["slug"] for detachment in detachments]
            self.assertEqual(
                len(detachment_slugs),
                len(set(detachment_slugs)),
                f"duplicate detachment slug in {faction['slug']}",
            )

    def test_loaded_factions_include_core(self):
        factions = load_factions()
        self.assertEqual(factions[0]["slug"], "core")
        self.assertTrue(all(faction["slug"] for faction in factions))

    def test_slugify_normalizes_curly_apostrophes(self):
        self.assertEqual(slugify("Emperor’s Children"), "emperors-children")


if __name__ == "__main__":
    unittest.main()

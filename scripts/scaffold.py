#!/usr/bin/env python3
"""Create folders + README stubs for every faction/detachment listed in data/factions.json.
Run again after adding detachments to the JSON; existing files are never overwritten.
Detachment entry format: {"slug": "court-of-the-phoenician", "name": "Court of the Phoenician", "status": "todo"}"""
from common import ROOT, load_factions
for f in load_factions():
    grp = f["group"].lower()
    base_dirs = [ROOT / "sources" / grp / f["slug"], ROOT / "cards" / f["slug"], ROOT / "decks" / f["slug"]] if grp != "core" else \
                [ROOT / "sources" / "core", ROOT / "cards" / "core", ROOT / "decks" / "core"]
    for d in base_dirs: d.mkdir(parents=True, exist_ok=True); (d / ".gitkeep").touch()
    for det in f.get("detachments", []):
        for d in (ROOT / "cards" / f["slug"] / det["slug"], ROOT / "sources" / grp / f["slug"] / "detachments"):
            d.mkdir(parents=True, exist_ok=True); (d / ".gitkeep").touch()
    r = ROOT / "sources" / grp / f["slug"] / "README.md" if grp != "core" else ROOT / "sources" / "core" / "README.md"
    if not r.exists():
        r.write_text(f"# {f['name']}\n\nDrop the print-tool PDF here (e.g. `{f['slug']}.pdf`), then:\n\n```bash\npython scripts/extract_cards.py {r.parent.as_posix().replace(str(ROOT)+'/','')}/{f['slug']}.pdf cards/{f['slug']}\npython scripts/make_backs.py {f['slug']}\npython scripts/build_deck.py {f['slug']} --base-url <raw url>\n```\n\nExpected: ~{f.get('stratagems_expected','?')} stratagems, {f.get('detachments_expected','?')} detachments.\n")
print("scaffolded")

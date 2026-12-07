"""Shared constants. Card geometry matches the PDF export of the stratagem print tool:
3x3 grid of 2.5in x 3.5in cards (180 x 252 pt) starting at (27.6, 44.16) pt."""
import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
X0, Y0, CW, CH = 27.6, 44.16, 180.0, 252.0
OUT_W, OUT_H = 2926, 4096          # "4K tall" card, exact 2.5:3.5 ratio
GROUP_COLORS = {"Core": (12, 62, 122), "Imperium": (150, 105, 10),
                "Chaos": (158, 10, 14), "Xenos": (6, 118, 100)}
def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "")).strip("-")
def load_factions():
    d = json.load(open(ROOT / "data" / "factions.json"))
    return [d["core"]] + d["factions"]

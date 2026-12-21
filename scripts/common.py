"""Shared constants. Card geometry matches the PDF export of the stratagem print tool:
3x3 grid of 2.5in x 3.5in cards (180 x 252 pt) starting at (27.6, 44.16) pt."""
import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
X0, Y0, CW, CH = 27.6, 44.16, 180.0, 252.0
OUT_W, OUT_H = 2926, 4096          # "4K tall" card, exact 2.5:3.5 ratio
GROUP_COLORS = {"Core": (12, 62, 122), "Imperium": (150, 105, 10),
                "Chaos": (158, 10, 14), "Xenos": (6, 118, 100)}
def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "").replace("’", "")).strip("-")
def load_factions():
    with (ROOT / "data" / "factions.json").open() as handle:
        d = json.load(handle)
    return [d["core"]] + d["factions"]

def find_source_pdf(faction, root=ROOT):
    source_dir = root / "sources" / faction["group"].lower() / faction["slug"]
    legacy_dir = root / "sources" / faction["slug"]
    preferred = [
        source_dir / f"{faction['slug']}.pdf",
        legacy_dir / f"{faction['slug']}.pdf",
    ]
    for path in preferred:
        if path.is_file():
            return path

    candidates = sorted({
        path
        for directory in (source_dir, legacy_dir)
        if directory.is_dir()
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() == ".pdf"
    })
    if len(candidates) > 1:
        names = ", ".join(str(path.relative_to(root)) for path in candidates)
        raise ValueError(
            f"multiple faction PDFs found for {faction['slug']}: {names}; "
            f"keep the combined faction PDF in {source_dir} or rename the intended PDF "
            f"to {faction['slug']}.pdf"
        )
    return candidates[0] if candidates else None

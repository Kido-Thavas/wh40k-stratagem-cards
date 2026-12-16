#!/usr/bin/env python3
"""Build Tabletop Simulator deck sheets (10x7 grid, last slot reserved => 69 cards/sheet)
plus a TTS saved-object JSON, from cards/<slug>/*.png and backs/<slug>.png.

  python scripts/build_deck.py necrons --base-url https://raw.githubusercontent.com/USER/REPO/main/decks/necrons
Rules cards: build_deck.py necrons-rules --cards cards/necrons/rules --recursive --back necrons
Options: --sheet-width 4096 (safe TTS max; try 8192 for sharper text)  --format jpg|png"""
import argparse, json, pathlib
from PIL import Image
from common import ROOT
COLS, ROWS, PER = 10, 7, 69
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("slug")
    ap.add_argument("--base-url", default="https://CHANGE.ME/decks"); ap.add_argument("--sheet-width", type=int, default=4096)
    ap.add_argument("--format", default="jpg", choices=["jpg", "png"]); ap.add_argument("--cards", default=None); ap.add_argument("--recursive", action="store_true"); ap.add_argument("--back", default=None); a = ap.parse_args()
    cdir = pathlib.Path(a.cards) if a.cards else ROOT / "cards" / a.slug
    files = sorted(cdir.rglob("*.png") if a.recursive else cdir.glob("*.png"))
    idx = {e["file"]: e["title"] for e in json.load(open(cdir / "index.json"))} if (cdir / "index.json").exists() else {}
    out = ROOT / "decks" / a.slug; out.mkdir(parents=True, exist_ok=True)
    cw = a.sheet_width // COLS; ch = round(cw * 252 / 180)
    deck_ids, cards, custom = [], [], {}
    for s, start in enumerate(range(0, len(files), PER), 1):
        sheet = Image.new("RGB", (cw * COLS, ch * ROWS), (0, 0, 0)); chunk = files[start:start + PER]
        for i, f in enumerate(chunk):
            sheet.paste(Image.open(f).convert("RGB").resize((cw, ch), Image.LANCZOS), ((i % COLS) * cw, (i // COLS) * ch))
            cid = s * 100 + i; deck_ids.append(cid)
            cards.append({"Name": "CardCustom", "Nickname": idx.get(f.name, f.stem), "CardID": cid,
                          "Transform": {"posX": 0, "posY": 0, "posZ": 0, "rotX": 0, "rotY": 180, "rotZ": 180, "scaleX": 1, "scaleY": 1, "scaleZ": 1}})
        name = f"{a.slug}_{s:02d}.{a.format}"
        sheet.save(out / name, quality=92) if a.format == "jpg" else sheet.save(out / name, optimize=True)
        custom[str(s)] = {"FaceURL": f"{a.base_url}/{name}", "BackURL": f"{a.base_url}/back.{a.format}",
                          "NumWidth": COLS, "NumHeight": ROWS, "BackIsHidden": True, "UniqueBack": False, "Type": 0}
        print("sheet", name, len(chunk), "cards", flush=True)
    back = ROOT / "backs" / f"{a.back or a.slug}.png"
    if back.exists(): Image.open(back).convert("RGB").resize((cw, ch), Image.LANCZOS).save(out / f"back.{a.format}", quality=92)
    obj = {"ObjectStates": [{"Name": "DeckCustom", "Nickname": f"{a.slug} stratagems", "Transform": {"posX": 0, "posY": 1, "posZ": 0, "rotX": 0, "rotY": 180, "rotZ": 180, "scaleX": 1, "scaleY": 1, "scaleZ": 1},
                             "DeckIDs": deck_ids, "CustomDeck": custom, "ContainedObjects": cards}]}
    json.dump(obj, open(out / f"{a.slug}.tts.json", "w"), indent=1)
    print(f"{len(files)} cards, {len(custom)} sheet(s) -> {out}")
if __name__ == "__main__": main()

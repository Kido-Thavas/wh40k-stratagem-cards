#!/usr/bin/env python3
"""Build Tabletop Simulator deck sheets (10x7 grid, last slot reserved => 69 cards/sheet)
plus a TTS saved-object JSON, from cards/<slug>/**/*.png and backs/<slug>.png.
Card folders: army-rule/, <detachment>/{detachment-rule,stratagems,enhancements}/ (see docs/adding-a-faction.md).

  python scripts/build_deck.py necrons --base-url https://raw.githubusercontent.com/USER/REPO/main/decks/necrons
Rules cards: build_deck.py necrons-rules --cards cards/necrons --kinds army-rule,detachment-rule,enhancements --back necrons
One detachment: build_deck.py necrons-canoptek-court --cards cards/necrons --detachment canoptek-court --kinds all --back necrons
--kinds: comma list of stratagems, army-rule, detachment-rule, enhancements, or all (default: stratagems).
Cards are ordered army rule, then per detachment: detachment rule, stratagems, enhancements.
Options: --sheet-width 4096 (safe TTS max; try 8192 for sharper text)  --format jpg|png"""
import argparse, json, pathlib
from PIL import Image
from common import ROOT
COLS, ROWS, PER = 10, 7, 69
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("slug")
    ap.add_argument("--base-url", default="https://CHANGE.ME/decks"); ap.add_argument("--sheet-width", type=int, default=4096)
    ap.add_argument("--format", default="jpg", choices=["jpg", "png"]); ap.add_argument("--cards", default=None); ap.add_argument("--back", default=None); ap.add_argument("--kinds", default="stratagems"); ap.add_argument("--detachment", default=None); a = ap.parse_args()
    cdir = pathlib.Path(a.cards) if a.cards else ROOT / "cards" / a.slug
    ORDER = {"detachment-rule": 0, "stratagems": 1, "enhancements": 2}
    kinds = set(ORDER) | {"army-rule"} if a.kinds == "all" else set(a.kinds.split(","))
    def parts(f):
        r = f.relative_to(cdir).parts; return r[0], (r[1] if len(r) > 2 else ""), f.name      # (detachment-or-army-rule, kind, file)
    found = []
    for f in cdir.rglob("*.png"):
        d, k, _ = parts(f)
        if d == "army-rule": d, k = "", "army-rule"
        if k in kinds or (d == "" and "army-rule" in kinds):
            if a.detachment is None or d == a.detachment: found.append((d != "", d, ORDER.get(k, 0), f.name, f))
    files = [x[-1] for x in sorted(found)]
    if not files:
        selection = f" for detachment '{a.detachment}'" if a.detachment else ""
        raise SystemExit(
            f"no cards found in {cdir}{selection} for kinds {','.join(sorted(kinds))}; "
            "generate the cards first or check the faction slug and card folders"
        )
    idx = {}
    for jf in cdir.glob("index*.json"): idx.update({e["file"]: e["title"] for e in json.load(open(jf))})
    out = ROOT / "decks" / a.slug; out.mkdir(parents=True, exist_ok=True)
    cw = a.sheet_width // COLS; ch = round(cw * 252 / 180)
    deck_ids, cards, custom = [], [], {}
    for s, start in enumerate(range(0, len(files), PER), 1):
        sheet = Image.new("RGB", (cw * COLS, ch * ROWS), (0, 0, 0)); chunk = files[start:start + PER]
        for i, f in enumerate(chunk):
            sheet.paste(Image.open(f).convert("RGB").resize((cw, ch), Image.LANCZOS), ((i % COLS) * cw, (i // COLS) * ch))
            cid = s * 100 + i; deck_ids.append(cid)
            cards.append({"Name": "CardCustom", "Nickname": idx.get(f.relative_to(cdir).as_posix(), f.stem), "CardID": cid,
                          "Transform": {"posX": 0, "posY": 0, "posZ": 0, "rotX": 0, "rotY": 180, "rotZ": 180, "scaleX": 1, "scaleY": 1, "scaleZ": 1}})
        name = f"{a.slug}_{s:02d}.{a.format}"
        sheet.save(out / name, quality=92) if a.format == "jpg" else sheet.save(out / name, optimize=True)
        custom[str(s)] = {"FaceURL": f"{a.base_url}/{name}", "BackURL": f"{a.base_url}/back.{a.format}",
                          "NumWidth": COLS, "NumHeight": ROWS, "BackIsHidden": True, "UniqueBack": False, "Type": 0}
        print("sheet", name, len(chunk), "cards", flush=True)
    back = ROOT / "backs" / f"{a.back or a.slug}.png"
    if back.exists(): Image.open(back).convert("RGB").resize((cw, ch), Image.LANCZOS).save(out / f"back.{a.format}", quality=92)
    deck_kind = "rules" if a.slug.endswith("-rules") else "stratagems"
    obj = {"ObjectStates": [{"Name": "DeckCustom", "Nickname": f"{a.slug.removesuffix('-rules')} {deck_kind}", "Transform": {"posX": 0, "posY": 1, "posZ": 0, "rotX": 0, "rotY": 180, "rotZ": 180, "scaleX": 1, "scaleY": 1, "scaleZ": 1},
                             "DeckIDs": deck_ids, "CustomDeck": custom, "ContainedObjects": cards}]}
    json.dump(obj, open(out / f"{a.slug}.tts.json", "w"), indent=1)
    print(f"{len(files)} cards, {len(custom)} sheet(s) -> {out}")
if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Crop every card out of a stratagem-print PDF and render it at 2926x4096 px.
Text is vector, so cards are re-rendered (not upscaled) and stay sharp.

  python scripts/extract_cards.py sources/xenos/necrons/necrons.pdf cards/necrons
Options: --pages 1-3   only some pages        --height 4096   output height
Resumable: existing files are skipped.  Needs: pip install pypdfium2 pillow"""
import argparse, json, re, pathlib
import pypdfium2 as pdfium
from PIL import Image
from common import X0, Y0, CW, CH, OUT_W, OUT_H, slugify

def cell_text(tp, ph, r, c, top_off=0, height=CH, left_pad=0, right_pad=0):
    left = X0 + c * CW + left_pad
    right = X0 + (c + 1) * CW - right_pad
    top = ph - (Y0 + r * CH + top_off)
    return tp.get_text_bounded(left=left, bottom=top - height, right=right, top=top).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("out")
    ap.add_argument("--pages", default=None); ap.add_argument("--height", type=int, default=OUT_H)
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    pdf = pdfium.PdfDocument(a.pdf)
    lo, hi = 1, len(pdf)
    if a.pages:
        p = [int(x) for x in a.pages.split("-")]; lo, hi = p[0], p[-1]
    scale = a.height / CH
    width = round(a.height * CW / CH)
    seen, n, index = {}, 0, []
    for pg in range(lo, hi + 1):
        page = pdf[pg - 1]; _, ph = page.get_size(); tp = page.get_textpage()
        for cell in range(9):
            r, c = divmod(cell, 3)
            if len(cell_text(tp, ph, r, c)) < 20: continue      # empty slot
            title = cell_text(tp, ph, r, c, height=26, left_pad=3, right_pad=46).replace("\r", " ").replace("\n", " ").strip()
            if not title: continue                                  # stray text, not a card
            n += 1
            slug = slugify(title.replace("…", "")).replace("-", "_").title() or f"card{n}"
            seen[slug] = seen.get(slug, 0) + 1
            if seen[slug] > 1: slug += f"_{seen[slug]}"
            fn = out / f"{n:02d}_{slug}.png"
            index.append({"file": fn.name, "title": title, "page": pg, "cell": cell})
            if fn.exists(): continue
            l, t = X0 + c * CW + 0.6, Y0 + r * CH + 0.6
            rr, b = X0 + (c + 1) * CW - 0.6, Y0 + (r + 1) * CH - 1.45   # trims dotted cut-line
            im = page.render(scale=scale, crop=(l, ph - b, page.get_size()[0] - rr, t)).to_pil().convert("RGB")
            im.resize((width, a.height), Image.LANCZOS).save(fn, optimize=True)
            print(fn.name, flush=True)
    json.dump(index, open(out / "index.json", "w"), indent=1, ensure_ascii=False)
    print(f"{n} cards -> {out}")
if __name__ == "__main__": main()

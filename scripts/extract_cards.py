#!/usr/bin/env python3
"""Crop every card out of a stratagem-print PDF and render it at 2926x4096 px.
Text is vector, so cards are re-rendered (not upscaled) and stay sharp.

  python scripts/extract_cards.py sources/xenos/necrons/necrons.pdf cards/necrons
Options: --pages 1-3   only some pages        --height 4096   output height
Cards are filed per detachment: <out>/<detachment>/stratagems/NN_name.png (detachment looked up by card title in
data/stratagems/<faction>.json, faction = name of the out folder, or --faction).
Only cards matched to the faction stratagem data are rendered; unmatched PDF cards are reported and skipped.
Resumable: existing files are skipped; cards left flat by older versions are moved into place instead of re-rendered.
Needs: pip install pypdfium2 pillow"""
import argparse, json, re, pathlib
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont
from common import ROOT, X0, Y0, CW, CH, OUT_W, OUT_H, slugify

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())


def title_font_size(title, font, max_width, min_size=1):
    """Return the largest smaller font size that keeps a complete title on one line."""
    size = font.size
    measured_width = font.getlength(title)
    if measured_width <= max_width:
        return size
    size = max(min_size, int(size * max_width / measured_width))
    while size > min_size:
        candidate = ImageFont.truetype(font.path, size)
        if candidate.getlength(title) <= max_width:
            return size
        size -= 1
    return min_size


def restore_title(image, title):
    """Replace the source PDF's ellipsized title with its full data-backed name.

    The upstream print tool clips long titles with CSS text-overflow: ellipsis.
    This redraws only the title bar, retaining the CP tab and the original card layout.
    """
    scale = image.width / 180.0
    bar_width = round(140 * scale)       # right pane ends before the 40px CP rail
    bar_height = round(36 * image.height / 252.0)
    title_text_width = round(122 * scale)  # 8px left + 10px right title padding
    draw = ImageDraw.Draw(image)
    draw.polygon(
        [(0, 0), (bar_width - round(12 * scale), 0),
         (bar_width, round(10 * image.height / 252.0)),
         (bar_width, bar_height), (0, bar_height)],
        fill="#050505",
    )

    font_size = round(14 * scale)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
    fitted_size = title_font_size(title, font, title_text_width, min_size=round(8 * scale))
    if fitted_size != font_size:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", fitted_size)

    bounds = draw.textbbox((0, 0), title, font=font)
    text_height = bounds[3] - bounds[1]
    text_y = max(0, (bar_height - text_height) // 2 - bounds[1])
    draw.text((round(8 * scale), text_y), title, fill="#dcecd2", font=font)
    return image

def load_names(faction):
    p = ROOT / "data" / "stratagems" / f"{faction}.json"
    if not p.exists(): return []
    return [
        (slugify(d["name"]), d["name"], norm(s["name"]), s["name"])
        for d in json.load(open(p, encoding="utf-8"))["detachments"]
        for s in d["stratagems"]
    ]

def pick(title, names, used):
    t = norm(title.replace("…", ""))
    if not t: return None, None, None
    for exact in (True, False):          # exact name first, then the truncated-title prefix match
        for i, (det, detachment_name, name, full) in enumerate(names):
            if i in used: continue
            if (name == t) if exact else (name.startswith(t) or t.startswith(name)):
                used.add(i); return det, detachment_name, full
    return None, None, None

def cell_text(tp, ph, r, c, top_off=0, height=CH, left_pad=0, right_pad=0):
    left = X0 + c * CW + left_pad
    right = X0 + (c + 1) * CW - right_pad
    top = ph - (Y0 + r * CH + top_off)
    return tp.get_text_bounded(left=left, bottom=top - height, right=right, top=top).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("out")
    ap.add_argument("--pages", default=None); ap.add_argument("--faction", default=None); ap.add_argument("--height", type=int, default=OUT_H)
    ap.add_argument("--strict", action="store_true", help="fail instead of silently omitting unmatched PDF cards")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    names = load_names(a.faction or out.resolve().name); used, per, unsorted = set(), {}, []
    if not names: print("! no data/stratagems/<faction>.json found: cards will go to _unsorted")
    pdf = pdfium.PdfDocument(a.pdf)
    lo, hi = 1, len(pdf)
    if a.pages:
        p = [int(x) for x in a.pages.split("-")]; lo, hi = p[0], p[-1]
    scale = a.height / CH
    width = round(a.height * CW / CH)
    seen, n, source_n, index = {}, 0, 0, []
    for pg in range(lo, hi + 1):
        page = pdf[pg - 1]; _, ph = page.get_size(); tp = page.get_textpage()
        for cell in range(9):
            r, c = divmod(cell, 3)
            if len(cell_text(tp, ph, r, c)) < 20: continue      # empty slot
            title = cell_text(tp, ph, r, c, height=26, left_pad=3, right_pad=46).replace("\r", " ").replace("\n", " ").strip()
            if not title: continue                                  # stray text, not a card
            source_n += 1
            old_slug = slugify(title.replace("…", "")).replace("-", "_").title() or f"card{source_n}"
            seen[old_slug] = seen.get(old_slug, 0) + 1
            if seen[old_slug] > 1: old_slug += f"_{seen[old_slug]}"
            old = out / f"{source_n:02d}_{old_slug}.png"
            det, detachment_name, full = pick(title, names, used)
            if not full:
                unsorted.append(title)
                continue
            n += 1
            title = full.upper(); slug = slugify(title).replace("-", "_").title()      # untruncated name from the data file
            per[det] = per.get(det, 0) + 1
            fn = out / det / "stratagems" / f"{per[det]:02d}_{slug}.png"; fn.parent.mkdir(parents=True, exist_ok=True)
            index.append({"file": fn.relative_to(out).as_posix(), "title": title, "detachment": det, "detachment_name": detachment_name, "page": pg, "cell": cell})
            if not fn.exists() and old.exists(): old.rename(fn); print("moved", old.name, "->", fn.relative_to(out).as_posix(), flush=True)
            if fn.exists():
                # Existing card PNGs also need the title repair; otherwise the resumable
                # path would preserve the old ellipsis forever.
                with Image.open(fn) as existing:
                    repaired = restore_title(existing.convert("RGB"), title)
                repaired.save(fn, optimize=True)
                continue
            l, t = X0 + c * CW + 0.6, Y0 + r * CH + 0.6
            rr, b = X0 + (c + 1) * CW - 0.6, Y0 + (r + 1) * CH - 1.45   # trims dotted cut-line
            im = page.render(scale=scale, crop=(l, ph - b, page.get_size()[0] - rr, t)).to_pil().convert("RGB")
            im = im.resize((width, a.height), Image.LANCZOS)\n            restore_title(im, title)\n            im.save(fn, optimize=True)
            print(fn.name, flush=True)
    json.dump(index, open(out / "index.json", "w"), indent=1, ensure_ascii=False)
    print(f"{n} cards -> {out}")
    print({d: c for d, c in per.items()})
    if unsorted:
        message = (
            f"{len(unsorted)} PDF card(s) could not be assigned to a detachment: "
            + "; ".join(unsorted)
        )
        if a.strict:
            raise SystemExit(message + ". Build stopped to prevent a partially sorted deck.")
        print("! skipped " + message)
if __name__ == "__main__": main()

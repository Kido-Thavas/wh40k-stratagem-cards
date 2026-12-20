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


def title_lines(title, font, max_width):
    """Wrap a title at word boundaries without dropping any of its text."""
    lines, current = [], ""
    for word in title.split():
        candidate = f"{current} {word}".strip()
        if current and font.getlength(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def title_needs_repair(source_title, full_title, image_width):
    """Detect PDF titles clipped by CSS even when PDF text extraction is complete."""
    if norm(source_title) != norm(full_title):
        return True
    scale = image_width / 180.0
    font_size = round(14 * 0.75 * scale)
    max_width = round(178 * 0.75 * scale)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
    return font.getlength(full_title) > max_width


def restore_title(image, title):
    """Replace the source PDF's ellipsized title with its full data-backed name.

    The upstream print tool clips long titles with CSS text-overflow: ellipsis.
    This redraws only the title bar, retaining the CP tab and original card layout.
    Long names wrap to two lines before the font is reduced.
    """
    scale = image.width / 180.0
    # Convert the source CSS's 96-dpi pixel dimensions to the PDF's 72-dpi points.
    css_to_points = 0.75
    bar_width = round(200 * css_to_points * scale)
    bar_height = round(36 * css_to_points * image.height / 252.0)
    title_text_width = round(178 * css_to_points * scale)
    content_height = round(27 * css_to_points * image.height / 252.0)
    draw = ImageDraw.Draw(image)
    draw.polygon(
        [(0, 0), (bar_width - round(12 * css_to_points * scale), 0),
         (bar_width, round(10 * css_to_points * image.height / 252.0)),
         (bar_width, bar_height), (0, bar_height)],
        fill="#050505",
    )

    font_size = round(14 * css_to_points * scale)
    min_size = max(1, round(8 * css_to_points * scale))
    while True:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
        lines = title_lines(title, font, title_text_width)
        if (
            len(lines) <= 2
            and font_size * len(lines) <= content_height
            and all(font.getlength(line) <= title_text_width for line in lines)
        ):
            break
        if font_size <= min_size:
            break
        font_size -= 1

    line_height = font_size
    text_y = max(0, (bar_height - line_height * len(lines)) // 2)
    for line in lines:
        draw.text((round(8 * css_to_points * scale), text_y), line, fill="#dcecd2", font=font)
        text_y += line_height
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
            source_title = cell_text(tp, ph, r, c, height=26, left_pad=3, right_pad=46).replace("\r", " ").replace("\n", " ").strip()
            if not source_title: continue                            # stray text, not a card
            source_n += 1
            old_slug = slugify(source_title.replace("…", "")).replace("-", "_").title() or f"card{source_n}"
            seen[old_slug] = seen.get(old_slug, 0) + 1
            if seen[old_slug] > 1: old_slug += f"_{seen[old_slug]}"
            old = out / f"{source_n:02d}_{old_slug}.png"
            det, detachment_name, full = pick(source_title, names, used)
            if not full:
                unsorted.append(source_title)
                continue
            n += 1
            title = full.upper(); slug = slugify(title).replace("-", "_").title()      # untruncated name from the data file
            per[det] = per.get(det, 0) + 1
            fn = out / det / "stratagems" / f"{per[det]:02d}_{slug}.png"; fn.parent.mkdir(parents=True, exist_ok=True)
            index.append({"file": fn.relative_to(out).as_posix(), "title": title, "detachment": det, "detachment_name": detachment_name, "page": pg, "cell": cell})
            if not fn.exists() and old.exists(): old.rename(fn); print("moved", old.name, "->", fn.relative_to(out).as_posix(), flush=True)
            if fn.exists():
                # Always repaint from the authoritative data title. The PDF text layer
                # can be complete even when the visible CSS title was ellipsized, so
                # width heuristics must not decide whether a card gets repaired.
                with Image.open(fn) as existing:
                    repaired = restore_title(existing.convert("RGB"), title)
                repaired.save(fn, optimize=True)
                print(f"title restored: {title}", flush=True)
                continue
            l, t = X0 + c * CW + 0.6, Y0 + r * CH + 0.6
            rr, b = X0 + (c + 1) * CW - 0.6, Y0 + (r + 1) * CH - 1.45   # trims dotted cut-line
            im = page.render(scale=scale, crop=(l, ph - b, page.get_size()[0] - rr, t)).to_pil().convert("RGB")
            im = im.resize((width, a.height), Image.LANCZOS)
            # Repaint every title from faction data so long titles are never
            # dependent on PDF text extraction or CSS overflow heuristics.
            restore_title(im, title)
            im.save(fn, optimize=True)
            print(f"title restored: {title}", flush=True)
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

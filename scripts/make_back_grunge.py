#!/usr/bin/env python3
"""Black, distressed-white-symbol card back (style of the reference notebook).
  python scripts/make_back_grunge.py emperors-children
Reference crop: assets/style/<name>_symbol_ref.png (white symbol on black). The symbol is mirrored from its left half
to remove obstructions (--axis = column of the vertical axis in the crop)."""
import argparse, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from common import ROOT, OUT_W as W, OUT_H as H
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def make(ref, axis, out, seed=7, width=2380, y_center=.47, mirror=True):
    rng = np.random.default_rng(seed)
    m = np.asarray(Image.open(ref).convert("L")).astype(float) / 255
    m[:, :8] = 0                                              # notebook edge in the photo
    m = np.clip((m - .22) / .4, 0, 1)
    if mirror:   # keep the original wherever it is clean; rebuild only the part hidden by the notebook band from the mirrored left half
        left = m[:, :axis + 1]; mir = np.concatenate([left, left[:, :-1][:, ::-1]], axis=1)
        orig = np.pad(m, ((0, 0), (0, mir.shape[1] - m.shape[1]))); m = np.where(np.arange(mir.shape[1])[None, :] < axis + 58, orig, mir)
    ys, xs = np.where(m > .25); m = m[max(ys.min() - 4, 0):ys.max() + 5, max(xs.min() - 4, 0):xs.max() + 5]
    s = width / m.shape[1]; sym = np.asarray(Image.fromarray((m * 255).astype("uint8")).resize((int(m.shape[1] * s), int(m.shape[0] * s)), Image.LANCZOS)).astype(float) / 255
    sym = gaussian_filter(sym, 3)
    h, w = sym.shape
    rough = gaussian_filter(rng.standard_normal((h, w)), 2.2); rough /= rough.std()
    fine = gaussian_filter(rng.standard_normal((h, w)), 0.8); fine /= fine.std()
    sym = smooth(sym + .16 * rough + .06 * fine, .42, .62)                # crisp, roughened edges
    dirt = gaussian_filter(rng.standard_normal((h, w)), 9); dirt /= dirt.std()
    grain = .86 + .10 * np.clip(dirt, -2, 2) / 2 + .05 * fine                # worn paint texture
    canvas = np.zeros((H, W)); x0, y0 = (W - w) // 2, int(H * y_center - h / 2)
    canvas[y0:y0 + h, x0:x0 + w] = sym * np.clip(grain, .6, 1)
    # stray specks around the symbol
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(210):
        cx = rng.normal(W / 2, 640); cy = rng.normal(H * y_center, 760); r = rng.uniform(2, 9) * (2.6 if rng.random() < .012 else 1)
        if 60 < cx < W - 60 and 60 < cy < H - 60:
            x1, y1 = int(cx - r - 2), int(cy - r - 2); sub = np.hypot(xx[y1:y1 + int(2 * r + 5), x1:x1 + int(2 * r + 5)] - cx, yy[y1:y1 + int(2 * r + 5), x1:x1 + int(2 * r + 5)] - cy)
            canvas[y1:y1 + sub.shape[0], x1:x1 + sub.shape[1]] = np.maximum(canvas[y1:y1 + sub.shape[0], x1:x1 + sub.shape[1]], (sub < r) * rng.uniform(.35, .9))
    bg = 9 + 3 * gaussian_filter(rng.standard_normal((H, W)), 30) / .02 * .02 * 40
    img = np.clip(bg[..., None] + canvas[..., None] * np.array([228, 228, 222]), 0, 255).astype("uint8")
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rectangle([84, 84, W - 85, H - 85], outline=(46, 46, 44), width=5)
    d.rectangle([0, 0, W - 1, H - 1], outline=(10, 10, 10), width=36); im.save(out, optimize=True)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--axis", type=int, default=117); ap.add_argument("--no-mirror", action="store_true"); a = ap.parse_args()
    make(ROOT / "assets/style" / f"{a.name}_symbol_ref.png" if a.name != "emperors-children" else ROOT / "assets/style/slaanesh_symbol_ref.png", a.axis, ROOT / "backs" / f"{a.name}.png", mirror=not a.no_mirror); print("ok")

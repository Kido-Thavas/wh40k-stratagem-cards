#!/usr/bin/env python3
"""Card backs: black card, thin white double frame, white line-art faction emblem, short rule + faction name. Black and white only.
  python scripts/make_backs.py            # every faction in data/factions.json
  python scripts/make_backs.py necrons    # one faction
Emblem = clean outline of assets/icons/<slug>.png (the 64 px two-tone icon from lexmechanic.com, rebuilt with crisp edges).
Factions without an icon get a generic line emblem; drop <slug>.png into assets/icons/ and re-run to replace it."""
import sys, math, io, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from common import ROOT, OUT_W as W, OUT_H as H, load_factions
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"   # change on Windows/macOS (Arial Bold works)
WHITE, LINE = (243, 243, 240), 15
EMBLEM_LINE, SMOOTH = 10, .33          # emblem line thickness (px at card scale); smoothing in source-icon pixels
def _sharp(x, w):
    t = np.clip((x - .5) / w + .5, 0, 1); return t * t * (3 - 2 * t)
def glyph_field(icon, max_w=2050, max_h=2300):
    """Two-tone icon -> smooth 0..1 glyph field at card scale (glyph = the light part of the icon).
    Uses the icon's anti-aliased edge pixels (sub-pixel info) + cubic-spline zoom, then a light smoothing,
    so curves stay clean while thin details survive."""
    a = np.asarray(Image.open(icon).convert("RGB")).astype(float)
    bg = np.median(np.concatenate([a[:3, :].reshape(-1, 3), a[-3:, :].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)]), axis=0)
    fg = np.array([242., 242., 236.])
    m = np.clip(((a - bg) @ (fg - bg)) / ((fg - bg) @ (fg - bg)), 0, 1)
    ys, xs = np.where(m > .35); m = m[max(ys.min() - 1, 0):ys.max() + 2, max(xs.min() - 1, 0):xs.max() + 2]
    h0, w0 = m.shape; k = min(max_w / w0, max_h / h0)
    z = ndimage.zoom(np.pad(m, 2, mode="edge"), k, order=3)
    z = ndimage.gaussian_filter(z, SMOOTH * k); c = int(2 * k)
    return np.clip(z[c:-c, c:-c], 0, 1)

def render_svg(svg, size=2400):
    """SVG -> RGBA image (longest side = size). Tries cairosvg (pip install cairosvg), then ImageMagick, then Inkscape."""
    try:
        import cairosvg
        w = cairosvg.svg2png(url=str(svg), output_width=size)
        im = Image.open(io.BytesIO(w)).convert("RGBA")
        if im.height > size: im = im.resize((int(im.width * size / im.height), size), Image.LANCZOS)
        return im
    except ImportError: pass
    for cmd in (["magick"], ["convert"]):
        if shutil.which(cmd[0]):
            r = subprocess.run(cmd + ["-background", "none", "-density", "600", str(svg), "-resize", f"{size}x{size}", "png:-"], capture_output=True)
            if r.returncode == 0 and r.stdout: return Image.open(io.BytesIO(r.stdout)).convert("RGBA")
    if shutil.which("inkscape"):
        r = subprocess.run(["inkscape", str(svg), "--export-type=png", f"--export-width={size}", "--export-filename=-"], capture_output=True)
        if r.returncode == 0 and r.stdout: return Image.open(io.BytesIO(r.stdout)).convert("RGBA")
    import svg_basic; return svg_basic.render(svg, size)       # built-in fallback (flat artwork)
def svg_field(svg, mode="alpha", max_w=2050, max_h=2300):
    """Vector icon -> 0..1 glyph field at card scale. mode 'alpha' = any painted pixel is glyph (default);
    'light' = only light-coloured pixels count (for icons that draw dark detail over a light shape)."""
    im = render_svg(svg); a = np.asarray(im).astype(float) / 255
    f = a[..., 3] if mode == "alpha" else a[..., 3] * np.clip((a[..., :3].mean(axis=2) - .35) / .3, 0, 1)
    ys, xs = np.where(f > .2); f = f[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h0, w0 = f.shape; k = min(max_w / w0, max_h / h0)
    g = Image.fromarray((f * 255).astype("uint8")).resize((max(1, int(w0 * k)), max(1, int(h0 * k))), Image.LANCZOS)
    return ndimage.gaussian_filter(np.asarray(g).astype(float) / 255, 1.2)
def outline_alpha(field, t=LINE):
    """Anti-aliased line of thickness t centred on the glyph edge (works for thin strokes too)."""
    inside = field > .5; pad = int(t) + 4
    inside = np.pad(inside, pad)
    sd = ndimage.distance_transform_edt(~inside) - ndimage.distance_transform_edt(inside)   # >0 outside, <0 inside
    a = np.clip(t / 2 - np.abs(sd) + .5, 0, 1)
    return a[pad:-pad, pad:-pad]
def tracked(d, xy, text, font, fill, track):
    ws = [d.textlength(c, font=font) for c in text]; x = xy[0] - (sum(ws) + track * (len(text) - 1)) / 2
    for c, w in zip(text, ws): d.text((x, xy[1]), c, font=font, fill=fill, anchor="lm"); x += w + track
def generic_emblem(d, cx, cy):
    for r, wd in [(980, 14), (850, 7)]:
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], outline=WHITE, width=wd)
    d.ellipse([cx - 470, cy - 470, cx + 470, cy + 470], outline=WHITE, width=LINE)
    for a in range(0, 360, 90):
        r = math.radians(a); d.line([(cx + math.cos(r) * 250, cy + math.sin(r) * 250), (cx + math.cos(r) * 620, cy + math.sin(r) * 620)], fill=WHITE, width=LINE)
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], outline=WHITE, width=LINE)
def make(name, out, icon=None, svg=None, svg_mode="alpha"):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img); cx, cy = W // 2, int(H * .455)
    if svg is not None or icon is not None:
        al = outline_alpha(svg_field(svg, svg_mode) if svg is not None else glyph_field(icon), EMBLEM_LINE); h, w = al.shape
        line = Image.new("RGB", (w, h), WHITE); img.paste(line, (cx - w // 2, cy - h // 2), Image.fromarray((al * 255).astype("uint8")))
        d = ImageDraw.Draw(img)
    else: generic_emblem(d, cx, cy)
    d.rectangle([40, 40, W - 41, H - 41], outline=WHITE, width=10); d.rectangle([76, 76, W - 77, H - 77], outline=WHITE, width=4)
    d.line([(W / 2 - 360, H - 400), (W / 2 + 360, H - 400)], fill=WHITE, width=6)
    f = ImageFont.truetype(FONT, 150 if len(name) < 17 else 118); tracked(d, (W / 2, H - 290), name.upper(), f, WHITE, 16)
    img.save(out, optimize=True)
if __name__ == "__main__":
    want = {x for x in sys.argv[1:] if not x.startswith("--")}; (ROOT / "backs").mkdir(exist_ok=True)
    for f in load_factions():
        if want and f["slug"] not in want: continue
        ic = ROOT / "assets" / "icons" / f"{f['slug']}.png"; sv = ROOT / "assets" / "svg" / f"{f['slug']}.svg"
        mode = (ROOT / "assets" / "svg" / f"{f['slug']}.mode").read_text().strip() if (ROOT / "assets" / "svg" / f"{f['slug']}.mode").exists() else "alpha"
        make(f["name"], ROOT / "backs" / f"{f['slug']}.png", ic if ic.exists() else None, sv if sv.exists() else None, mode)
        print("back:", f["slug"], "(svg)" if sv.exists() else "(png icon)" if ic.exists() else "(generic emblem)", flush=True)

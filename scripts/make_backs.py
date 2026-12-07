#!/usr/bin/env python3
"""Generate card backs. One per faction (accent colour by group), written to backs/<slug>.png
  python scripts/make_backs.py            # all factions in data/factions.json
  python scripts/make_backs.py necrons    # one faction"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from common import ROOT, OUT_W as W, OUT_H as H, GROUP_COLORS, load_factions
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FC = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
PALE = (214, 232, 200)
def tracked(d, xy, text, font, fill, track):
    ws = [d.textlength(c, font=font) for c in text]; x = xy[0] - (sum(ws) + track * (len(text) - 1)) / 2
    for c, w in zip(text, ws): d.text((x, xy[1]), c, font=font, fill=fill, anchor="lm"); x += w + track
def make(name, sub, accent, seed, out):
    random.seed(seed); im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(20 + 14 * t), int(28 + 14 * t), int(14 + 8 * t)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for _ in range(26):
        cx, cy, r = random.randint(-400, W + 400), random.randint(-400, H + 400), random.randint(250, 1300)
        a0 = random.randint(0, 360); a1 = a0 + random.randint(40, 200)
        ld.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=(120, 160, 95, random.randint(55, 110)), width=random.choice([4, 5, 7]))
        ang = math.radians(a1); nx, ny, nr = cx + r * math.cos(ang), cy + r * math.sin(ang), random.randint(14, 30)
        ld.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=(130, 175, 105, 120))
    for _ in range(14):
        cx, cy, r = random.randint(0, W), random.randint(0, H), random.randint(120, 420)
        ld.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(120, 160, 95, 70), width=5)
    lay = lay.filter(ImageFilter.GaussianBlur(2)); im.paste(lay, (0, 0), lay)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse([-W * .35, -H * .2, W * 1.35, H * 1.2], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(400))
    im = Image.composite(im, Image.new("RGB", (W, H), (6, 9, 5)), vg.point(lambda v: int(110 + v * .57))); d = ImageDraw.Draw(im)
    hb = 470; d.rectangle([0, 0, W, hb], fill=(5, 5, 5)); tracked(d, (W / 2, hb / 2), "STRATAGEM", ImageFont.truetype(FB, 330), PALE, 14)
    d.rectangle([0, hb, W, hb + 240], fill=accent); tracked(d, (W / 2, hb + 120), sub, ImageFont.truetype(FB, 128), (245, 245, 240), 30)
    cx, cy = W / 2, H * .585
    for r, wd in [(980, 18), (860, 10), (740, 6)]:
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], outline=(200, 225, 185), width=wd)
    d.ellipse([cx - 470, cy - 470, cx + 470, cy + 470], outline=PALE, width=16)
    d.ellipse([cx - 330, cy - 330, cx + 330, cy + 330], outline=tuple(min(v + 90, 255) for v in accent), width=10)
    for a in range(0, 360, 90):
        rr = math.radians(a); d.line([(cx + math.cos(rr) * 250, cy + math.sin(rr) * 250), (cx + math.cos(rr) * 560, cy + math.sin(rr) * 560)], fill=PALE, width=18)
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=PALE)
    py = H - 330 - 36; d.rectangle([0, py, W, py + 330], fill=(5, 5, 5)); d.rectangle([0, py - 18, W, py], fill=accent)
    tracked(d, (W / 2, py + 165), name.upper(), ImageFont.truetype(FC, 215 if len(name) < 12 else 175 if len(name) < 20 else 140), PALE, 18)
    d.rectangle([0, 0, W - 1, H - 1], outline=(10, 10, 10), width=36); im.save(out, optimize=True)
if __name__ == "__main__":
    want = set(sys.argv[1:]); (ROOT / "backs").mkdir(exist_ok=True)
    for i, f in enumerate(load_factions()):
        if want and f["slug"] not in want: continue
        sub = "CORE STRATAGEM" if f["group"] == "Core" else "FACTION STRATAGEM"
        make(f["name"], sub, GROUP_COLORS[f["group"]], i + 1, ROOT / "backs" / f"{f['slug']}.png"); print("back:", f["slug"], flush=True)

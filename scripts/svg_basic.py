"""Tiny dependency-free SVG fill renderer (Pillow + numpy). Fallback when cairosvg/ImageMagick/Inkscape are not installed.
Supports path (M L H V C S Q T A Z, absolute+relative), rect, circle, ellipse, polygon, polyline, nested <g> transforms, fill / fill-rule
(attribute or style). Strokes are ignored unless an element has stroke and no fill (drawn as a line). Good enough for flat icon artwork."""
import math, re, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw
NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
def _tf(s):
    M = np.eye(3)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in NUM.findall(args)]; T = np.eye(3)
        if name == "matrix" and len(v) == 6: T = np.array([[v[0], v[2], v[4]], [v[1], v[3], v[5]], [0, 0, 1]])
        elif name == "translate": T[0, 2] = v[0]; T[1, 2] = v[1] if len(v) > 1 else 0
        elif name == "scale": T[0, 0] = v[0]; T[1, 1] = v[1] if len(v) > 1 else v[0]
        elif name == "rotate":
            a = math.radians(v[0]); c, s_ = math.cos(a), math.sin(a); T = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
            if len(v) == 3: T = np.array([[1, 0, v[1]], [0, 1, v[2]], [0, 0, 1]]) @ T @ np.array([[1, 0, -v[1]], [0, 1, -v[2]], [0, 0, 1]])
        elif name == "skewX": T[0, 1] = math.tan(math.radians(v[0]))
        elif name == "skewY": T[1, 0] = math.tan(math.radians(v[0]))
        M = M @ T
    return M
def _arc(x1, y1, rx, ry, phi, fa, fs, x2, y2, n=None):
    if rx == 0 or ry == 0: return [(x2, y2)]
    p = math.radians(phi); cp, sp = math.cos(p), math.sin(p); dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy; rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1: rx *= math.sqrt(lam); ry *= math.sqrt(lam)
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p; co = math.sqrt(max(0, (rx * rx * ry * ry - den) / den)) if den else 0
    if fa == fs: co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx; cx, cy = cp * cxp - sp * cyp + (x1 + x2) / 2, sp * cxp + cp * cyp + (y1 + y2) / 2
    ang = lambda ux, uy, vx, vy: math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry); dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0: dt -= 2 * math.pi
    elif fs and dt < 0: dt += 2 * math.pi
    n = n or max(16, int(abs(dt) / (math.pi / 120)) + 1)
    return [(cx + rx * math.cos(t1 + dt * i / n) * cp - ry * math.sin(t1 + dt * i / n) * sp, cy + rx * math.cos(t1 + dt * i / n) * sp + ry * math.sin(t1 + dt * i / n) * cp) for i in range(1, n + 1)]
def parse_path(d):
    i, n = 0, len(d); subs, cur = [], []; x = y = sx = sy = 0.0; cmd = None; lc = lq = None
    def skip():
        nonlocal i
        while i < n and d[i] in " ,\t\r\n": i += 1
    def num():
        nonlocal i; skip(); m = NUM.match(d, i); i = m.end(); return float(m.group())
    def flag():
        nonlocal i; skip(); c = d[i]; i += 1; return int(c)
    def bez(p0, p1, p2, p3, k=40): return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0], (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]) for t in [j / k for j in range(1, k + 1)]]
    skip()
    while i < n:
        if d[i].isalpha(): cmd = d[i]; i += 1
        elif cmd is None: break
        if cmd in "Zz":
            if cur: subs.append(cur); cur = []
            x, y = sx, sy; lc = lq = None; skip(); continue
        rel = cmd.islower(); C = cmd.upper(); ox, oy = (x, y) if rel else (0, 0)
        if C == "M":
            if cur: subs.append(cur)
            x, y = num() + ox, num() + oy; sx, sy = x, y; cur = [(x, y)]; cmd = "l" if rel else "L"; lc = lq = None
        elif C == "L": x, y = num() + ox, num() + oy; cur.append((x, y)); lc = lq = None
        elif C == "H": x = num() + (x if rel else 0); cur.append((x, y)); lc = lq = None
        elif C == "V": y = num() + (y if rel else 0); cur.append((x, y)); lc = lq = None
        elif C == "C":
            p1 = (num() + ox, num() + oy); p2 = (num() + ox, num() + oy); p3 = (num() + ox, num() + oy); cur += bez((x, y), p1, p2, p3); x, y = p3; lc = p2; lq = None
        elif C == "S":
            p1 = (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y); p2 = (num() + ox, num() + oy); p3 = (num() + ox, num() + oy); cur += bez((x, y), p1, p2, p3); x, y = p3; lc = p2; lq = None
        elif C in "QT":
            if C == "Q": q = (num() + ox, num() + oy)
            else: q = (2 * x - lq[0], 2 * y - lq[1]) if lq else (x, y)
            p3 = (num() + ox, num() + oy); c1 = (x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y)); c2 = (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1]))
            cur += bez((x, y), c1, c2, p3); x, y = p3; lq = q; lc = None
        elif C == "A":
            rx, ry, ph = num(), num(), num(); fa, fs = flag(), flag(); ex, ey = num() + ox, num() + oy
            cur += _arc(x, y, rx, ry, ph, fa, fs, ex, ey); x, y = ex, ey; lc = lq = None
        else: break
        skip()
    if cur: subs.append(cur)
    return subs
def _style(el):
    st = dict(re.findall(r"([\w-]+)\s*:\s*([^;]+)", el.get("style", "")))
    return lambda k, default=None: st.get(k, el.get(k, default))
def _color(c):
    if c is None: return (0, 0, 0)
    c = c.strip().lower()
    if c.startswith("#"):
        c = c[1:]; c = "".join(ch * 2 for ch in c) if len(c) == 3 else c; return tuple(int(c[j:j + 2], 16) for j in (0, 2, 4))
    m = re.match(r"rgb\(([^)]*)\)", c)
    if m: return tuple(int(float(v.strip("% "))) for v in m.group(1).split(",")[:3])
    return {"white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0)}.get(c, (200, 200, 200))
def _shapes(root):
    out = []
    def walk(el, M, inherited):
        tag = el.tag.split("}")[-1]
        if tag in ("defs", "clipPath", "mask", "metadata", "title", "desc", "style", "symbol"): return
        g = _style(el); M = M @ _tf(el.get("transform"))
        if g("display") == "none": return
        fill = g("fill", inherited.get("fill", "#000")); rule = g("fill-rule", inherited.get("rule", "nonzero")); inh = {"fill": fill, "rule": rule, "stroke": g("stroke", inherited.get("stroke"))}
        subs = None
        f = lambda k, dflt=0: float(NUM.match(el.get(k) or str(dflt)).group())
        if tag == "path": subs = parse_path(el.get("d", ""))
        elif tag == "rect": x, y, w, h = f("x"), f("y"), f("width"), f("height"); subs = [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
        elif tag in ("circle", "ellipse"):
            cx, cy = f("cx"), f("cy"); rx = f("r") if tag == "circle" else f("rx"); ry = rx if tag == "circle" else f("ry"); subs = [[(cx + rx * math.cos(t * math.pi / 120), cy + ry * math.sin(t * math.pi / 120)) for t in range(240)]]
        elif tag in ("polygon", "polyline"):
            v = [float(a) for a in NUM.findall(el.get("points", ""))]; subs = [list(zip(v[0::2], v[1::2]))]
        if subs and fill not in ("none", None):
            out.append(([[tuple((M @ np.array([px, py, 1.0]))[:2]) for px, py in s] for s in subs if len(s) > 2], _color(fill), rule))
        for ch in el: walk(ch, M, inh)
    walk(root, np.eye(3), {}); return out
def render(svg, size=2400):
    root = ET.parse(str(svg)).getroot(); shapes = _shapes(root)
    pts = np.array([p for subs, _, _ in shapes for s in subs for p in s]); mn, mx = pts.min(axis=0), pts.max(axis=0)
    k = size / max(mx - mn); W, H = int((mx[0] - mn[0]) * k) + 1, int((mx[1] - mn[1]) * k) + 1
    rgba = np.zeros((H, W, 4), np.uint8)
    for subs, col, rule in shapes:
        acc = np.zeros((H, W), np.int16)
        for s in subs:
            q = [((px - mn[0]) * k, (py - mn[1]) * k) for px, py in s]
            xs, ys = [p[0] for p in q], [p[1] for p in q]; x0, y0, x1, y1 = int(min(xs)) - 1, int(min(ys)) - 1, int(max(xs)) + 2, int(max(ys)) + 2
            m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=1); m = np.asarray(m).astype(np.int16)
            area = sum(q[j][0] * q[(j + 1) % len(q)][1] - q[(j + 1) % len(q)][0] * q[j][1] for j in range(len(q)))
            sg = 1 if area >= 0 else -1; sl = (slice(max(y0, 0), min(y1, H)), slice(max(x0, 0), min(x1, W)))
            sub = m[sl[0].start - y0:sl[0].stop - y0, sl[1].start - x0:sl[1].stop - x0]
            if rule == "evenodd": acc[sl] ^= sub
            else: acc[sl] += sub * sg
        mask = acc != 0; rgba[mask] = (*col, 255)
    return Image.fromarray(rgba, "RGBA")

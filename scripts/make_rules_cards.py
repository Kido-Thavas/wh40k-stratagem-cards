#!/usr/bin/env python3
"""Army rule, detachment rule and enhancement cards from the Wahapedia CSV export in data/source/wahapedia/.
  python scripts/make_rules_cards.py necrons emperors-children      # chosen factions
  python scripts/make_rules_cards.py --all --height 2048            # everything, smaller
Options: --kinds army,detachment,enhancement   --include-boarding   --height 4096
Output: cards/<faction>/army-rule/ and cards/<faction>/<detachment>/{detachment-rule,enhancements}/NN_name.png (+ index-rules.json).
Resumable; cards from the old cards/<faction>/rules/... layout are moved into place."""
import argparse, csv, io, json, re, pathlib
import rules_lib as rc
from common import ROOT, slugify
SRC = ROOT / "data/source/wahapedia"
ALIAS = {"imperial-agents": "agents-of-the-imperium"}
def rd(f): return list(csv.DictReader(io.StringIO((SRC / f"{f}.csv").read_text(encoding="utf-8-sig")), delimiter="|"))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("slugs", nargs="*"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--kinds", default="army,detachment,enhancement"); ap.add_argument("--include-boarding", action="store_true")
    ap.add_argument("--height", type=int, default=4096)
    ap.add_argument("--template-pdf", default=str(ROOT / "sources/xenos/necrons/necrons.pdf")); a = ap.parse_args()
    kinds = set(a.kinds.split(",")); D, DA, A, E, F = (rd(x) for x in ["Detachments", "Detachment_abilities", "Abilities", "Enhancements", "Factions"])
    det = {d["id"]: d for d in D}; fslug = {f["id"]: ALIAS.get(slugify(f["name"].replace("’", "'")), slugify(f["name"].replace("’", "'"))) for f in F}
    fname = {f["id"]: f["name"] for f in F}
    wanted = {fid for fid, s in fslug.items() if a.all or s in a.slugs}
    tpl = rc.template(a.template_pdf, 8, 4, a.height)
    def boarding(did): return det.get(did, {}).get("type") == "Boarding Actions" and not a.include_boarding
    def leader(e):
        t = re.sub(r"<[^>]+>", "", e["support_leader"] or "").replace("LEADER:", "").strip(); return [f"**LEADER:** {t}"] if t else []
    jobs = []   # (faction_id, subdir, kind, title, sub, legend, html, box, footer, chips, extra)
    for fid in sorted(wanted):
        if "army" in kinds:
            for x in A:
                if x["faction_id"] == fid:
                    jobs.append((fid, "army-rule", "army", x["name"], "Army Rule – " + fname[fid], x["legend"], x["description"], ("ARMY", ""), None, (), []))
        if "detachment" in kinds:
            for x in DA:
                if x["faction_id"] == fid and not boarding(x["detachment_id"]):
                    d = det.get(x["detachment_id"], {}); ch = [c.strip() for c in (d.get("force_disposition") or "").split(",") if c.strip()]
                    jobs.append((fid, f"{slugify(x['detachment'])}/detachment-rule", "detachment", x["name"], "Detachment Rule – " + x["detachment"], x["legend"], x["description"], (d.get("dp") or "BA", "DP"), fname[fid], ch, []))
        if "enhancement" in kinds:
            for x in E:
                if x["faction_id"] == fid and not boarding(x["detachment_id"]):
                    jobs.append((fid, f"{slugify(x['detachment'])}/enhancements", "enhancement", x["name"], "Enhancement – " + x["detachment"], x["legend"], x["description"], (x["cost"], "PTS"), fname[fid], ["Upgrade"] if x["upgrade"] == "true" else [], leader(x)))
    index = {}; n = {}
    for fid, sub, kind, title, banner, legend, desc, box, foot, chips, extra in jobs:
        s = fslug[fid]; out = ROOT / "cards" / s / sub; out.mkdir(parents=True, exist_ok=True)
        d = sub.split("/")[0]; oldsub = "army" if kind == "army" else (f"detachments/{d}" if kind == "detachment" else f"enhancements/{d}")
        n[(s, sub)] = n.get((s, sub), 0) + 1; fn = out / f"{n[(s, sub)]:02d}_{slugify(title)}.png"
        index.setdefault(s, []).append({"file": fn.relative_to(ROOT / "cards" / s).as_posix(), "kind": kind, "title": title, "context": banner})
        old = ROOT / "cards" / s / "rules" / oldsub / fn.name          # layout of earlier versions
        if old.exists() and not fn.exists(): old.rename(fn); print("moved", old.name, flush=True)
        if fn.exists() or fn.with_name(fn.stem + "_1.png").exists(): continue
        rc.build(tpl, kind, title.upper(), banner, legend, desc, fn, box, foot, chips, extra, H=a.height); print(fn.name, flush=True)
    for s, v in index.items(): json.dump(v, open(ROOT / "cards" / s / "index-rules.json", "w"), indent=1, ensure_ascii=False)
    print({s: len(v) for s, v in index.items()})
if __name__ == "__main__": main()

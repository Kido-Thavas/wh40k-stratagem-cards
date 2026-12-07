#!/usr/bin/env python3
"""After creating your GitHub repo, point the TTS JSON files at it:
  python scripts/rewrite_urls.py YOUR_USER YOUR_REPO [branch]"""
import sys, json, glob
from common import ROOT
user, repo = sys.argv[1], sys.argv[2]; br = sys.argv[3] if len(sys.argv) > 3 else "main"
for p in glob.glob(str(ROOT / "decks" / "*" / "*.tts.json")):
    d = json.load(open(p)); slug = p.split("/")[-2]
    for o in d["ObjectStates"]:
        for k, v in o["CustomDeck"].items():
            for key in ("FaceURL", "BackURL"):
                v[key] = f"https://raw.githubusercontent.com/{user}/{repo}/{br}/decks/{slug}/{v[key].rsplit('/', 1)[-1]}"
    json.dump(d, open(p, "w"), indent=1); print("updated", p)

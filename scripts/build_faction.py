#!/usr/bin/env python3
"""One command to build (or rebuild) everything for a faction. Adding a new faction = drop its print-tool PDF and run this.

  python scripts/build_faction.py necrons                 # stratagems (if a PDF exists) + rules cards + back + TTS decks
  python scripts/build_faction.py orks --height 2048      # faster, smaller preview run
Steps are skipped when their input is missing, with a message saying what to provide.
Faction slugs are listed in data/factions.json (all 23 factions + core are already there)."""
import argparse, subprocess, sys
from common import ROOT, find_source_pdf, load_factions
def run(*a): print("->", " ".join(a), flush=True); subprocess.run([sys.executable, *a], cwd=ROOT / "scripts", check=True)
ap = argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--height", default="4096")
ap.add_argument("--user", default="Kido-Thavas"); ap.add_argument("--repo", default="wh40k-stratagem-cards")
ap.add_argument("--no-rules", action="store_true", help="skip army, detachment, and enhancement rule cards")
a = ap.parse_args()
factions = {f["slug"]: f for f in load_factions()}
if a.slug not in factions: sys.exit(f"unknown faction '{a.slug}' - see data/factions.json")
base = f"https://raw.githubusercontent.com/{a.user}/{a.repo}/main/decks"
run("scaffold.py")
try:
    pdf = find_source_pdf(factions[a.slug])
except ValueError as exc:
    sys.exit(str(exc))
if pdf:
    run("extract_cards.py", str(pdf), f"../cards/{a.slug}", "--height", a.height)
    run("build_deck.py", a.slug, "--base-url", f"{base}/{a.slug}")
else:
    print(f"! no stratagem PDF found under sources/{factions[a.slug]['group'].lower()}/{a.slug} - add the combined faction PDF")
if a.slug != "core" and not a.no_rules:
    run("make_rules_cards.py", a.slug, "--height", a.height)
    run("build_deck.py", f"{a.slug}-rules", "--cards", f"../cards/{a.slug}", "--kinds", "army-rule,detachment-rule,enhancements", "--back", a.slug, "--base-url", f"{base}/{a.slug}-rules")
print("done:", a.slug)

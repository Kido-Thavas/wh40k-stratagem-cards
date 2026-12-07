#!/usr/bin/env python3
"""Print a markdown status table from data/factions.json (paste into README)."""
from common import load_factions
print("| Group | Faction | Stratagems | Detachments | Status |\n|---|---|---|---|---|")
for f in load_factions():
    print(f"| {f['group']} | {f['name']} | {f.get('stratagems_expected','')} | {f.get('detachments_expected','')} | {f['status']} |")

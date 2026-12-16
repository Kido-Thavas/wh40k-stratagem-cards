#!/usr/bin/env python3
"""Unified Warhammer 40K stratagem card workflow.

This script simplifies the process of adding a new faction by:
1. Creating directory structure
2. Extracting stratagems from PDF (if provided)
3. Building rule cards from Wahapedia CSV data
4. Generating card backs
5. Building TTS deck JSON and sheets

Usage:
    python scripts/run.py <faction-slug> [options]

Options:
    --pdf PATH           Path to PDF file (optional, auto-detects if not provided)
    --rules              Build rule cards from Wahapedia CSV
    --back               Generate card back image
    --deck               Build TTS deck JSON and sheets
    --scaffold           Only create directory structure
    --all                Skip stratagem extraction, run rules + back + deck
    --help               Show this help

Examples:
    python scripts/run.py necrons --pdf sources/xenos/necrons/necrons.pdf --all
    python scripts/run.py emperors-children --rules --back --deck

Workflow:
    1. Add faction to data/factions.json with detachments list
    2. Run this script with your PDF and options
    3. Commit sources/, data/, decks/, backs/, assets/
"""
import argparse, json, os, pathlib, subprocess, sys
from common import ROOT, GROUP_COLORS, slugify, load_factions

def get_faction_group(slug):
    """Determine faction group from factions.json or slug pattern."""
    d = json.load(open(ROOT / "data" / "factions.json"))
    for f in [d["core"]] + d.get("factions", []):
        if f.get("slug") == slug:
            return f.get("group", "Xenos").lower()
    # Fallback: infer from slug
    if slug in ("core", "boarding-actions", "challenger", "core-abilities", "mission-pack"):
        return "Core"
    if slug in ("emperor's-children", "alpha-league", "black-legion", "chaos-space-marines", 
                "deathguard", "thousand-sons", "worldeaters", "chaos-nids", "chaos-daemons",
                "daemons", "chaos-imperial-armour", "chaos-astra-militarum"):
        return "Chaos"
    if slug in ("space-marines", "blood-angels", "dark-angels", "grey knights", 
                "ultramarines", "impulsus", "imperial-champions"):
        return "Imperium"
    return "Xenos"

def create_dirs(slug):
    """Create all necessary directories for a faction."""
    group = get_faction_group(slug)
    
    # Create source directories
    source_dir = ROOT / "sources" / group / slug
    source_dir.mkdir(parents=True, exist_ok=True)
    (source_dir / ".gitkeep").touch(exist_ok=True)
    
    # Create detachments directory
    detachments_dir = source_dir / "detachments"
    detachments_dir.mkdir(parents=True, exist_ok=True)
    (detachments_dir / ".gitkeep").touch(exist_ok=True)
    
    # Create card output directories
    cards_dir = ROOT / "cards" / slug
    cards_dir.mkdir(parents=True, exist_ok=True)
    
    # Create detachment card dirs
    det_dir = cards_dir / "detachments"
    det_dir.mkdir(parents=True, exist_ok=True)
    
    # Create decks directory
    (ROOT / "decks" / slug).mkdir(parents=True, exist_ok=True)
    
    # Ensure backs directory exists
    (ROOT / "backs").mkdir(exist_ok=True)
    
    print(f"  Created directory structure for {slug} (group: {group})")
    return group

def extract_pdf(pdf_path, slug, group):
    """Extract cards from PDF using extract_cards.py."""
    pdf_path = pathlib.Path(pdf_path)
    if not pdf_path.is_absolute():
        pdf_path = ROOT / pdf_path
    
    if not pdf_path.exists():
        print(f"  Warning: PDF not found at {pdf_path}. Skipping stratagem extraction.")
        return False
    
    cmd = [
        sys.executable, str(ROOT / "scripts" / "extract_cards.py"),
        str(pdf_path),
        str(ROOT / "cards" / slug)
    ]
    print(f"  Extracting stratagems from {pdf_path}...")
    try:
        subprocess.run(cmd, check=True)
        print(f"  Stratagem extraction complete for {slug}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  Warning: PDF extraction failed: {e}")
        return False

def build_rules(slug, height=4096, include_boarding=False):
    """Build rule cards from Wahapedia CSV using make_rules_cards.py."""
    cmd = [
        sys.executable, str(ROOT / "scripts" / "make_rules_cards.py"),
        slug, "--all", "--height", str(height)
    ]
    if include_boarding:
        cmd.append("--include-boarding")
    print(f"  Building rule cards for {slug}...")
    subprocess.run(cmd, check=True)
    print(f"  Rule cards complete for {slug}")

def generate_back(slug, grunge=False):
    """Generate card back image using make_backs.py."""
    cmd = [sys.executable, str(ROOT / "scripts" / "make_backs.py"), slug]
    if grunge:
        cmd.insert(1, "--grunge")
    print(f"  Generating card back for {slug}...")
    subprocess.run(cmd, check=True)
    print(f"  Card back complete for {slug}")

def build_deck(slug, base_url):
    """Build TTS deck JSON and sheets using build_deck.py."""
    cmd = [
        sys.executable, str(ROOT / "scripts" / "build_deck.py"),
        slug, "--base-url", base_url
    ]
    print(f"  Building TTS deck (base_url: {base_url})...")
    subprocess.run(cmd, check=True)
    print(f"  TTS deck complete for {slug}")

def update_deck_urls(user, repo, branch="main"):
    """Update URLs in deck JSON files to point to the current repo."""
    cmd = [sys.executable, str(ROOT / "scripts" / "rewrite_urls.py"), user, repo, branch]
    print(f"  Updating deck URLs to {user}/{repo} ({branch})...")
    subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser(description="Unified Warhammer 40K stratagem card workflow")
    ap.add_argument("slug", nargs="?", help="Faction slug (e.g., necrons, space-marines)")
    ap.add_argument("--pdf", help="Path to PDF file")
    ap.add_argument("--rules", action="store_true", help="Build rule cards")
    ap.add_argument("--back", action="store_true", help="Generate card back")
    ap.add_argument("--deck", action="store_true", help="Build TTS deck")
    ap.add_argument("--grunge", action="store_true", help="Grunge-style card backs")
    ap.add_argument("--scaffold", action="store_true", help="Only create directory structure")
    ap.add_argument("--all", "--full", action="store_true", help="Run all steps except PDF extraction")
    ap.add_argument("--height", type=int, default=4096, help="Card height for rule cards")
    ap.add_argument("--base-url", default="", help="Base URL for deck JSON")
    ap.add_argument("--url-repo", help="Update deck URLs (format: user/repo)")
    ap.add_argument("--url-branch", default="main", help="Branch for deck URLs")
    a = ap.parse_args()

    # Get slug from argument or load all factions if none specified
    if a.slug:
        slugs = [a.slug]
    else:
        d = json.load(open(ROOT / "data" / "factions.json"))
        slugs = [f["slug"] for f in [d["core"]] + d.get("factions", [])]

    for slug in slugs:
        print(f"\n=== Processing: {slug} ===")
        
        group = create_dirs(slug)
        
        # Handle scaffold-only mode
        if a.scaffold:
            continue
        
        # Handle --all mode (skip PDF extraction)
        if a.all:
            if a.rules or a.all:
                build_rules(slug, a.height)
            if a.back or a.all:
                generate_back(slug, a.grunge)
            if a.deck or a.all:
                base_url = a.base_url or f"https://raw.githubusercontent.com/Kido-Thavas/wh40k-stratagem-cards/main/decks/{slug}"
                build_deck(slug, base_url)
            continue
        
        # Find PDF - check provided path, then auto-detect locations
        pdf_path = a.pdf
        if not pdf_path:
            for grp in ["xenos", "imperium", "chaos", "core"]:
                if grp == "core":
                    test_path = ROOT / "sources" / "core" / f"{slug}.pdf"
                else:
                    test_path = ROOT / "sources" / grp / slug / f"{slug}.pdf"
                if test_path.exists():
                    pdf_path = test_path
                    break
        
        # Extract PDF if found
        if pdf_path:
            extract_pdf(pdf_path, slug, group)
        elif a.pdf and not os.path.exists(a.pdf):
            print(f"  Warning: Specified PDF not found: {a.pdf}")
        
        # Build other components if requested
        if a.rules:
            build_rules(slug, a.height)
        if a.back:
            generate_back(slug, a.grunge)
        if a.deck:
            base_url = a.base_url or f"https://raw.githubusercontent.com/Kido-Thavas/wh40k-stratagem-cards/main/decks/{slug}"
            build_deck(slug, base_url)
    
    # Handle URL updates
    if a.url_repo:
        user, repo = a.url_repo.split("/") if "/" in a.url_repo else (a.url_repo, "repo")
        update_deck_urls(user, repo, a.url_branch)

if __name__ == "__main__":
    main()
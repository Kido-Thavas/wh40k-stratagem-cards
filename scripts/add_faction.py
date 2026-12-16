#!/usr/bin/env python3
"""Add a new faction to the stratagem cards project.

Usage:
    python scripts/add_faction.py --name "Faction Name" --slug "faction-slug" --group "Imperium" --pdf path/to/faction.pdf

This script will:
1. Prompt for confirmation of faction details
2. Copy PDF to sources/<group>/<slug>/<slug>.pdf
3. Create necessary directories
4. Update data/factions.json with faction info
5. Run extract_cards.py (if PDF exists)
6. Run make_backs.py
7. Run build_deck.py

Options:
    --name           Faction display name (required)
    --slug           Folder/identifier slug (required, lowercase with hyphens)
    --group          Group: Core, Imperium, Chaos, or Xenos (required)
    --pdf            Path to stratagem-print PDF (optional, will prompt if not provided)
    --stratagems     Expected number of stratagems (auto-detected from PDF if available)
    --detachments    Expected number of detachments (default: auto-calculate)
    --base-url       Base URL for TTS deck JSON
    --skip-extract   Skip card extraction step
    --skip-build     Skip deck building step
    --dry-run        Show what would be done without making changes
"""
import argparse, json, math, os, re, shutil, pathlib, subprocess, sys
from PIL import Image
from common import ROOT, GROUP_COLORS, OUT_W, OUT_H

def validate_slug(slug):
    """Convert to valid folder slug."""
    return re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")

def count_pages_in_pdf(pdf_path):
    """Count pages in PDF using pypdfium2 if available."""
    try:
        import pypdfium2
        return len(pypdfium2.PdfDocument(pdf_path))
    except:
        return None

def detect_stratagems_from_pdf(pdf_path):
    """Try to auto-detect stratagem count from PDF."""
    pages = count_pages_in_pdf(pdf_path)
    if pages:
        # PDF is 3x3 grid per page, estimate stratagems
        # Page 1+ typically have 9 cells each
        total_cells = pages * 9
        # But typically only ~6-7 per page on first page, fewer on subsequent
        # Use actual extraction for accurate count
        return None
    return None

def load_factions_json():
    """Load and return factions.json data."""
    fpath = ROOT / "data" / "factions.json"
    if not fpath.exists():
        return {
            "edition": "11th",
            "data_source_note": "",
            "core": {
                "slug": "core",
                "name": "Core",
                "group": "Core",
                "stratagems_expected": 11,
                "status": "cards-done",
                "detachments": []
            },
            "factions": []
        }
    with open(fpath) as f:
        return json.load(f)

def save_factions_json(data):
    """Save factions.json data."""
    fpath = ROOT / "data" / "factions.json"
    with open(fpath, "w") as f:
        json.dump(data, f, indent=2)

def create_dir_structure(slug, group):
    """Create required directories for a new faction."""
    paths = {
        "sources": ROOT / "sources" / group / slug,
        "cards": ROOT / "cards" / slug,
        "decks": ROOT / "decks" / slug,
        "detachments": ROOT / "sources" / group / slug / "detachments",
    }
    for name, path in paths.items():
        path.mkdir(parents=True, exist_ok=True)
        (path / ".gitkeep").touch(exist_ok=True)
    return paths

def add_to_factions_json(data, slug, name, group, stratagems_expected, detachments_expected):
    """Add faction entry to factions.json."""
    faction = {
        "slug": slug,
        "name": name,
        "group": group,
        "stratagems_expected": stratagems_expected,
        "detachments_expected": detachments_expected,
        "status": "todo",
        "detachments": []
    }
    
    # Check if already exists
    for i, f in enumerate(data["factions"]):
        if f["slug"] == slug:
            data["factions"][i] = faction
            print(f"Updating existing faction: {name}")
            return
    
    data["factions"].append(faction)
    data["factions"].sort(key=lambda x: (x["group"], x["name"]))
    print(f"Added new faction: {name}")

def generate_readme(slug, name, group):
    """Generate source README.md for faction."""
    group_lower = group.lower()
    stratagems = "?", detachments = "?"
    readme_path = ROOT / "sources" / group_lower / slug / "README.md"
    
    content = f"""# {name}

Drop the print-tool PDF here (e.g. `{slug}.pdf`), then:

```bash
python scripts/extract_cards.py sources/{group_lower}/{slug}/{slug}.pdf cards/{slug}
python scripts/make_backs.py {slug}
python scripts/build_deck.py {slug} --base-url <raw url>
```

Expected: ~{stratagems} stratagems, {detachments} detachments.

## Adding Detachments

```python
python scripts/add_detachments.py {slug}
```

## After Extraction Complete

1. Move card images from `cards/{slug}/` to your git LFS or attach to Releases
2. Add TTS deck files to `decks/{slug}/`
3. Update `data/factions.json` with actual counts
4. Run `python scripts/status.py`
"""
    readme_path.write_text(content)
    print(f"Created: {readme_path}")

def copy_pdf(pdf_path, dest_path):
    """Copy PDF to destination, creating parent dirs if needed."""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pdf_path, dest_path)
    print(f"Copied: {pdf_path} -> {dest_path}")

def prompt_for_detachments(expected_count):
    """Prompt user to enter detachment names."""
    detachments = []
    print(f"\nEnter {expected_count} detachment names (or press Enter to skip):")
    for i in range(expected_count):
        name = input(f"  Detachment {i+1}/{expected_count}: ").strip()
        if name:
            slug = validate_slug(name)
            detachments.append({
                "slug": slug,
                "name": name,
                "status": "todo"
            })
    return detachments

def run_script(script_name, *args):
    """Run a Python script and return success status."""
    cmd = [sys.executable, str(ROOT / "scripts" / script_name)] + [str(a) for a in args]
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0

def main():
    ap = argparse.ArgumentParser(description="Add a new Warhammer 40K faction to the project")
    ap.add_argument("--name", help="Faction display name")
    ap.add_argument("--slug", help="Folder/identifier slug (lowercase with hyphens)")
    ap.add_argument("--group", choices=["Core", "Imperium", "Chaos", "Xenos"], help="Faction group")
    ap.add_argument("--pdf", help="Path to stratagem-print PDF")
    ap.add_argument("--stratagems", type=int, help="Expected number of stratagems")
    ap.add_argument("--detachments", type=int, help="Expected number of detachments")
    ap.add_argument("--base-url", default="https://raw.githubusercontent.com/USER/REPO/main/decks", help="Base URL for TTS deck")
    ap.add_argument("--dry-run", action="store_true", help="Show what would be done")
    ap.add_argument("--interactive", "-i", action="store_true", help="Interactive mode (prompt for missing args)")
    a = ap.parse_args()
    
    # Interactive mode: prompt for missing arguments
    if a.interactive or not all([a.name, a.slug, a.group]):
        if not a.name:
            a.name = input("Faction Name: ").strip()
        if not a.slug:
            slug_input = input("Slug (lowercase with hyphens): ").strip()
            a.slug = validate_slug(slug_input) if slug_input else None
        if not a.group:
            print("Group options: Core, Imperium, Chaos, Xenos")
            a.group = input("Group: ").strip().title()
    
    if not all([a.name, a.slug, a.group]):
        ap.error("Missing required arguments: --name, --slug, --group (or use -i for interactive)")
    
    a.slug = validate_slug(a.slug)
    
    print(f"\n{'='*60}")
    print(f"Adding Faction: {a.name}")
    print(f"Slug: {a.slug}")
    print(f"Group: {a.group}")
    print(f"{'='*60}\n")
    
    if a.dry_run:
        print("DRY RUN - Would perform the following actions:")
        print(f"  1. Create directories under sources/{a.group.lower()}/{a.slug}/")
        print(f"  2. Copy PDF to sources/{a.group.lower()}/{a.slug}/{a.slug}.pdf")
        print(f"  3. Update data/factions.json")
        print(f"  4. Run extract_cards.py")
        print(f"  5. Run make_backs.py")
        print(f"  6. Run build_deck.py")
        return
    
    group_lower = a.group.lower()
    pdf_dest = ROOT / "sources" / group_lower / a.slug / f"{a.slug}.pdf"
    
    # Handle PDF
    if a.pdf:
        copy_pdf(a.pdf, pdf_dest)
    elif input(f"\nPDF already exists at {pdf_dest}? (y/n): ").lower() != 'y':
        a.pdf = input(f"Path to PDF: ").strip() or None
        if a.pdf and pathlib.Path(a.pdf).exists():
            copy_pdf(a.pdf, pdf_dest)
    
    # Create directories
    print("\nCreating directory structure...")
    paths = create_dir_structure(a.slug, a.group)
    
    # Generate README
    generate_readme(a.slug, a.name, a.group)
    
    # Load and update factions.json
    data = load_factions_json()
    
    # Auto-detect stratagem count if not provided
    stratagems = a.stratagems
    if not stratagems and a.pdf:
        stratagems = detect_stratagems_from_pdf(a.pdf) or 0
    
    detachments = a.detachments or 0
    
    # Prompt for detachments
    if detachments > 0:
        print(f"\nYou have {detachments} expected detachments to enter:")
        confirm = input("Enter detachment names now? (y/n): ").lower()
        if confirm == 'y':
            det_names = prompt_for_detachments(detachments)
            if det_names:
                detachments = det_names
    
    # Add to factions.json
    add_to_factions_json(data, a.slug, a.name, a.group, 
                          stratagems or 0, 
                          detachments if isinstance(detachments, int) else len(detachments))
    save_factions_json(data)
    
    # Run extraction if PDF exists
    if (ROOT / "sources" / group_lower / a.slug / f"{a.slug}.pdf").exists():
        print("\nExtracting cards from PDF...")
        run_script("extract_cards.py", 
                    f"sources/{group_lower}/{a.slug}/{a.slug}.pdf", 
                    f"cards/{a.slug}")
        run_script("make_backs.py", a.slug)
        if input("\nBuild TTS deck? (y/n): ").lower() == 'y':
            run_script("build_deck.py", a.slug, "--base-url", a.base_url)
    
    # Print next steps
    print(f"\n{'='*60}")
    print(f"faction '{a.slug}' added successfully!")
    print(f"\nNext steps:")
    print(f"  1. Review cards/{a.slug}/ for extracted images")
    print(f"  2. Update index.json with correct titles if needed")
    print(f"  3. Run git add sources/{group_lower}/{a.slug}/ data/factions.json")
    print(f"  4. Upload cards/*.png to git LFS or attach to Releases")
    print(f"  5. Commit decks/{a.slug}/, backs/{a.slug}.png, data/")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
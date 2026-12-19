#!/usr/bin/env python3
"""Build stratagem, rules, enhancement, and special-move TTS decks for a faction."""
from __future__ import annotations

import argparse
import pathlib
import shutil
import subprocess
import sys

from common import ROOT, find_source_pdf, load_factions


def run(*arguments: str) -> None:
    command = [sys.executable, *arguments]
    print("->", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT / "scripts", check=True)


def cleanup_legacy_deck_layout(
    slug: str,
    *,
    stratagems_built: bool,
    rules_built: bool,
    decks_root: pathlib.Path = ROOT / "decks",
) -> None:
    """Remove the pre-nesting files only after their replacements were generated."""
    faction_dir = decks_root / slug
    if stratagems_built and faction_dir.is_dir():
        for path in faction_dir.iterdir():
            if not path.is_file():
                continue
            if (
                path.name in {"back.jpg", "back.png", f"{slug}.tts.json"}
                or (path.stem.startswith(f"{slug}_") and path.suffix.lower() in {".jpg", ".png"})
            ):
                path.unlink()

    if rules_built:
        for legacy_dir in (decks_root / f"{slug}-rules", decks_root / f"{slug}-special-moves"):
            if legacy_dir.is_dir():
                shutil.rmtree(legacy_dir)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("slug")
    parser.add_argument("--height", default="4096")
    parser.add_argument("--format", choices=("png", "jpg"), default="png")
    parser.add_argument("--user", default="Kido-Thavas")
    parser.add_argument("--repo", default="wh40k-stratagem-cards")
    parser.add_argument(
        "--no-rules", action="store_true",
        help="skip army, detachment, enhancement, and special-move cards",
    )
    args = parser.parse_args(argv)

    factions = {faction["slug"]: faction for faction in load_factions()}
    if args.slug not in factions:
        parser.error(f"unknown faction '{args.slug}' - see data/factions.json")

    base_url = (
        f"https://raw.githubusercontent.com/{args.user}/{args.repo}/main/decks"
    )
    run("scaffold.py")

    try:
        source_pdf = find_source_pdf(factions[args.slug])
    except ValueError as exc:
        parser.error(str(exc))

    stratagems_built = bool(source_pdf)
    rules_built = False

    if source_pdf:
        run(
            "extract_cards.py", str(source_pdf), f"../cards/{args.slug}",
            "--height", args.height, "--strict",
        )
        run(
            "build_deck.py", args.slug,
            "--base-url", f"{base_url}/{args.slug}/stratagems",
            "--format", args.format,
        )
    else:
        group = factions[args.slug]["group"].lower()
        print(
            f"! no stratagem PDF found under sources/{group}/{args.slug}; "
            "add the combined faction PDF to build the stratagem deck"
        )

    if args.slug == "core" or args.no_rules:
        cleanup_legacy_deck_layout(
            args.slug,
            stratagems_built=stratagems_built,
            rules_built=rules_built,
        )
        print("done:", args.slug)
        return

    run("make_rules_cards.py", args.slug, "--height", args.height)
    run(
        "build_deck.py", f"{args.slug}-rules",
        "--cards", f"../cards/{args.slug}",
        "--kinds", "army-rule,detachment-rule,enhancements",
        "--back", args.slug,
        "--base-url", f"{base_url}/{args.slug}/rules",
        "--format", args.format,
    )

    rules_built = True
    special_move_dir = ROOT / "cards" / args.slug / "special-move-types"
    special_move_cards = sorted(special_move_dir.glob("*.png")) if special_move_dir.is_dir() else []
    if special_move_cards:
        run(
            "build_deck.py", f"{args.slug}-special-moves",
            "--cards", f"../cards/{args.slug}",
            "--kinds", "special-move-types",
            "--back", args.slug,
            "--shape", "landscape",
            "--base-url", f"{base_url}/{args.slug}/special-moves",
            "--format", args.format,
        )

    cleanup_legacy_deck_layout(
        args.slug,
        stratagems_built=stratagems_built,
        rules_built=rules_built,
    )
    print("done:", args.slug)


if __name__ == "__main__":
    main()

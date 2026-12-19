#!/usr/bin/env python3
"""Generate army, detachment, enhancement, and special-move rule cards.

Wahapedia's pipe-delimited export can contain unquoted line breaks inside HTML
fields. Use wahapedia_csv.read_pipe_csv so a logical record is never truncated.
Named str11Wrap panels are emitted as their own cards, which keeps complex
army and detachment abilities readable instead of flattening every sub-rule.
"""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import re
import shutil

import rules_lib as rc
from common import ROOT, load_factions, slugify
from rules_index import index_rendered_files
from special_move_cards import (
    extract_rule_panels,
    parse_special_move_types,
    render_special_move_card,
)
from wahapedia_csv import read_pipe_csv

SRC = ROOT / "data/source/wahapedia"
ALIAS = {"imperial-agents": "agents-of-the-imperium"}


def rd(filename: str) -> list[dict[str, str]]:
    path = SRC / f"{filename}.csv"
    if filename in {"Abilities", "Detachment_abilities", "Detachments"}:
        return read_pipe_csv(path)
    # Enhancements.csv and Factions.csv use different ID layouts, so their
    # rows do not match the nine-digit record-start marker used above.
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="|"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--kinds", default="army,detachment,enhancement")
    ap.add_argument("--include-boarding", action="store_true")
    ap.add_argument("--height", type=int, default=4096)
    ap.add_argument("--template-pdf", default=str(ROOT / "sources/xenos/necrons/necrons.pdf"))
    args = ap.parse_args()

    kinds = {kind.strip() for kind in args.kinds.split(",") if kind.strip()}
    invalid_kinds = kinds - {"army", "detachment", "enhancement"}
    if invalid_kinds:
        ap.error(f"unknown rule kind(s): {', '.join(sorted(invalid_kinds))}")
    known_slugs = {faction["slug"] for faction in load_factions()}
    unknown_slugs = set(args.slugs) - known_slugs
    if unknown_slugs:
        ap.error(f"unknown faction slug(s): {', '.join(sorted(unknown_slugs))}")
    if not args.all and not args.slugs:
        ap.error("provide one or more faction slugs, or use --all")

    detachments, detachment_abilities, abilities, enhancements, factions = (
        rd(name) for name in (
            "Detachments", "Detachment_abilities", "Abilities", "Enhancements", "Factions"
        )
    )
    detachment_by_id = {item["id"]: item for item in detachments}
    faction_slug = {
        item["id"]: ALIAS.get(
            slugify(item["name"].replace("’", "'")),
            slugify(item["name"].replace("’", "'")),
        )
        for item in factions
    }
    faction_name = {item["id"]: item["name"] for item in factions}
    wanted_ids = {
        faction_id for faction_id, slug in faction_slug.items()
        if args.all or slug in args.slugs
    }
    template = rc.template(args.template_pdf, 8, 4, args.height)
    stratagem_detachments: dict[str, set[str]] = {}

    def is_boarding(detachment_id: str) -> bool:
        detachment = detachment_by_id.get(detachment_id, {})
        if detachment.get("type") != "Boarding Actions" or args.include_boarding:
            return False
        slug = faction_slug.get(detachment.get("faction_id"))
        if not slug:
            return True
        if slug not in stratagem_detachments:
            path = ROOT / "data" / "stratagems" / f"{slug}.json"
            entries = json.loads(path.read_text(encoding="utf-8"))["detachments"] if path.is_file() else []
            stratagem_detachments[slug] = {
                slugify(entry["name"])
                for entry in entries
                if entry.get("stratagems")
            }
        return slugify(detachment.get("name", "")) not in stratagem_detachments[slug]

    def leader_restriction(enhancement: dict[str, str]) -> list[str]:
        value = re.sub(
            r"<[^>]+>", "", enhancement.get("support_leader", "") or ""
        ).replace("LEADER:", "").strip()
        return [f"**LEADER:** {value}"] if value else []

    # (faction ID, relative directory, kind, title, subtitle, legend, HTML,
    #  point box, footer, chips, extra blocks)
    jobs: list[tuple] = []
    special_move_jobs: list[tuple] = []

    for faction_id in sorted(wanted_ids):
        if "army" in kinds:
            for ability in abilities:
                if ability["faction_id"] != faction_id:
                    continue
                if ability["name"].casefold() == "special move types":
                    intro, moves = parse_special_move_types(ability["description"])
                    if not moves:
                        raise SystemExit(
                            f"{faction_name[faction_id]} Special Move Types has no parsed moves; "
                            "check that the complete Wahapedia Abilities.csv export was imported"
                        )
                    special_move_jobs.extend((faction_id, intro, move) for move in moves)
                    continue

                intro_html, panels = extract_rule_panels(ability["description"])
                intro_has_text = bool(rc.html_to_blocks(intro_html))
                if panels:
                    if intro_has_text:
                        jobs.append((
                            faction_id, "army-rule", "army", ability["name"],
                            "Army Rule – " + faction_name[faction_id], ability["legend"],
                            intro_html, ("ARMY", ""), None, (), [],
                        ))
                    for panel in panels:
                        jobs.append((
                            faction_id, "army-rule", "army", panel.title,
                            "Army Rule – " + ability["name"], "", panel.html,
                            ("ARMY", ""), None, (), [],
                        ))
                else:
                    jobs.append((
                        faction_id, "army-rule", "army", ability["name"],
                        "Army Rule – " + faction_name[faction_id], ability["legend"],
                        ability["description"], ("ARMY", ""), None, (), [],
                    ))

        if "detachment" in kinds:
            for ability in detachment_abilities:
                if ability["faction_id"] != faction_id or is_boarding(ability["detachment_id"]):
                    continue
                detachment = detachment_by_id.get(ability["detachment_id"], {})
                chips = [
                    part.strip()
                    for part in (detachment.get("force_disposition") or "").split(",")
                    if part.strip()
                ]
                directory = f"{slugify(ability['detachment'])}/detachment-rule"
                intro_html, panels = extract_rule_panels(ability["description"])
                if panels:
                    if rc.html_to_blocks(intro_html):
                        jobs.append((
                            faction_id, directory, "detachment", ability["name"],
                            "Detachment Rule – " + ability["detachment"], ability["legend"],
                            intro_html, (detachment.get("dp") or "BA", "DP"),
                            faction_name[faction_id], chips, [],
                        ))
                    for panel in panels:
                        jobs.append((
                            faction_id, directory, "detachment", panel.title,
                            "Detachment Rule – " + ability["detachment"], "", panel.html,
                            (detachment.get("dp") or "BA", "DP"),
                            faction_name[faction_id], chips, [],
                        ))
                else:
                    jobs.append((
                        faction_id, directory, "detachment", ability["name"],
                        "Detachment Rule – " + ability["detachment"], ability["legend"],
                        ability["description"], (detachment.get("dp") or "BA", "DP"),
                        faction_name[faction_id], chips, [],
                    ))

        if "enhancement" in kinds:
            for enhancement in enhancements:
                if enhancement["faction_id"] != faction_id or is_boarding(enhancement["detachment_id"]):
                    continue
                directory = f"{slugify(enhancement['detachment'])}/enhancements"
                jobs.append((
                    faction_id, directory, "enhancement", enhancement["name"],
                    "Enhancement – " + enhancement["detachment"], enhancement["legend"],
                    enhancement["description"], (enhancement["cost"], "PTS"),
                    faction_name[faction_id],
                    ["Upgrade"] if enhancement["upgrade"] == "true" else [],
                    leader_restriction(enhancement),
                ))

    if not jobs and not special_move_jobs:
        requested = "all factions" if args.all else ", ".join(args.slugs)
        raise SystemExit(
            f"no army rules, detachment rules, or enhancements found for {requested}; "
            "check data/source/wahapedia CSVs and faction-name mappings"
        )

    index: dict[str, list[dict[str, str]]] = {}
    special_move_index: dict[str, list[dict[str, str]]] = {}
    counters: dict[tuple[str, str], int] = {}

    def add_index(slug: str, paths: list[pathlib.Path], kind: str, title: str, context: str) -> None:
        index.setdefault(slug, []).extend(index_rendered_files(
            ROOT / "cards" / slug,
            paths,
            kind=kind,
            title=title,
            context=context,
        ))

    for (faction_id, subdir, kind, title, subtitle, legend, description,
         point_box, footer, chips, extra) in jobs:
        slug = faction_slug[faction_id]
        output_dir = ROOT / "cards" / slug / subdir
        output_dir.mkdir(parents=True, exist_ok=True)
        counter_key = (slug, subdir)
        counters[counter_key] = counters.get(counter_key, 0) + 1
        output_file = output_dir / f"{counters[counter_key]:02d}_{slugify(title)}.png"

        old_subdir = (
            "army" if kind == "army" else
            f"detachments/{subdir.split('/')[0]}" if kind == "detachment" else
            f"enhancements/{subdir.split('/')[0]}"
        )
        old_file = ROOT / "cards" / slug / "rules" / old_subdir / output_file.name
        if old_file.exists() and not output_file.exists():
            output_file.parent.mkdir(parents=True, exist_ok=True)
            old_file.rename(output_file)
            print("moved", old_file.name, flush=True)

        split_prefix = f"{output_file.stem}_"
        split_files = sorted(
            (
                path for path in output_file.parent.glob(f"{output_file.stem}_*.png")
                if path.stem[len(split_prefix):].isdigit()
            ),
            key=lambda path: int(path.stem[len(split_prefix):]),
        )
        if output_file.exists():
            for path in split_files:
                path.unlink()
            rendered_files = [output_file]
        elif split_files:
            rendered_files = split_files
        else:
            generated, _images = rc.build(
                template, kind, title.upper(), subtitle, legend, description,
                output_file, point_box, footer, chips, extra, H=args.height,
            )
            rendered_files = [pathlib.Path(path) for path in generated]
            print(", ".join(path.name for path in rendered_files), flush=True)

        add_index(slug, rendered_files, kind, title, subtitle)

    # Special moves live in their own root folder and get their own landscape TTS deck.
    # Remove the previous nested location so old portrait cards cannot be included
    # in the standard rules deck after a rebuild on an existing working directory.
    special_counts: dict[str, int] = {}
    for faction_id, _intro, move in special_move_jobs:
        slug = faction_slug[faction_id]
        legacy_dir = ROOT / "cards" / slug / "army-rule" / "special-move-types"
        if legacy_dir.exists():
            shutil.rmtree(legacy_dir)
        special_dir = ROOT / "cards" / slug / "special-move-types"
        special_dir.mkdir(parents=True, exist_ok=True)
        special_counts[slug] = special_counts.get(slug, 0) + 1
        output_file = special_dir / f"{special_counts[slug]:02d}_{slugify(move.title)}.png"
        # Always regenerate this small set so a renderer update cannot leave stale PNGs.
        render_special_move_card(move, output_file, height=args.height)
        print(output_file.name, flush=True)
        special_move_index.setdefault(slug, []).extend(index_rendered_files(
            ROOT / "cards" / slug,
            [output_file],
            kind="special-move-types",
            title=f"{move.title.title()} (Special Move Type)",
            context="Special Move Types",
        ))

    for slug, entries in index.items():
        index_path = ROOT / "cards" / slug / "index-rules.json"
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(
            json.dumps(entries, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    for slug, entries in special_move_index.items():
        index_path = ROOT / "cards" / slug / "index-special-moves.json"
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(
            json.dumps(entries, indent=1, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    print(
        f"{sum(len(entries) for entries in index.values())} rules cards and "
        f"{sum(len(entries) for entries in special_move_index.values())} special-move cards "
        f"indexed across {len(set(index) | set(special_move_index))} faction(s): "
        + ", ".join(
            f"{slug}=rules:{len(index.get(slug, []))},special:{len(special_move_index.get(slug, []))}"
            for slug in sorted(set(index) | set(special_move_index))
        )
    )


if __name__ == "__main__":
    main()

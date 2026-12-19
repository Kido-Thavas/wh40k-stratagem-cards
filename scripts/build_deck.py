#!/usr/bin/env python3
"""Build TTS decks from rendered faction cards.

High-detail sheets keep every texture within TTS's recommended 4096px limit.
Portrait and sideways-landscape cards use portrait 5x3 texture cells (14 cards);
square decks use 5x5 (24 cards), reserving the final slot on each sheet.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
from dataclasses import dataclass

from PIL import Image, ImageOps

from common import ROOT, slugify


@dataclass(frozen=True)
class DeckLayout:
    columns: int
    rows: int
    per_sheet: int
    card_width: int
    card_height: int

    @property
    def sheet_width(self) -> int:
        return self.columns * self.card_width

    @property
    def sheet_height(self) -> int:
        return self.rows * self.card_height


def deck_layout(shape: str, sheet_width: int) -> DeckLayout:
    """Return exact TTS tile and sheet geometry for supported card shapes."""
    if sheet_width < 700:
        raise ValueError("sheet width must be at least 700 pixels")
    # Fewer cards per sheet give each card roughly twice the pixel width
    # while keeping both sheet dimensions at or below 4096px.
    if shape == "portrait":
        columns, rows, ratio = 5, 3, 252 / 180
    elif shape == "square":
        columns, rows, ratio = 5, 5, 1.0
    elif shape == "landscape":
        # TTS card textures remain portrait-shaped. Rotate landscape artwork
        # into portrait atlas cells, then rotate the card object on the table.
        columns, rows, ratio = 5, 3, 252 / 180
    else:
        raise ValueError(f"unknown card shape: {shape}")

    card_width = sheet_width // columns
    card_height = round(card_width * ratio)
    return DeckLayout(
        columns=columns,
        rows=rows,
        per_sheet=columns * rows - 1,
        card_width=card_width,
        card_height=card_height,
    )


def deck_output_directory(
    deck_slug: str,
    decks_root: pathlib.Path = ROOT / "decks",
) -> pathlib.Path:
    """Return the nested output folder for a faction's deck type."""
    if deck_slug.endswith("-special-moves"):
        faction_slug = deck_slug.removesuffix("-special-moves")
        deck_type = "special-moves"
    elif deck_slug.endswith("-rules"):
        faction_slug = deck_slug.removesuffix("-rules")
        deck_type = "rules"
    else:
        faction_slug = deck_slug
        deck_type = "stratagems"
    return pathlib.Path(decks_root) / faction_slug / deck_type


def card_parts(card_path: pathlib.Path, cards_dir: pathlib.Path) -> tuple[str, str, str]:
    """Return (detachment, kind, filename) for a supported card path."""
    relative = card_path.relative_to(cards_dir)
    parts = relative.parts
    if not parts:
        raise ValueError(f"card path is outside the cards directory: {card_path}")
    if parts[0] == "army-rule":
        return "", "army-rule", card_path.name
    if parts[0] == "special-move-types":
        return "", "special-move-types", card_path.name
    if len(parts) >= 3:
        return parts[0], parts[1], card_path.name
    return parts[0], "", card_path.name


def collect_card_files(
    cards_dir: pathlib.Path,
    kinds: set[str],
    detachment: str | None = None,
    detachment_order: dict[str, int] | None = None,
) -> list[pathlib.Path]:
    """Find cards, grouped by the faction export's detachment order."""
    kind_order = {
        "army-rule": 0,
        "special-move-types": 1,
        "detachment-rule": 2,
        "stratagems": 3,
        "enhancements": 4,
    }
    detachment_order = detachment_order or {}
    found = []
    for path in cards_dir.rglob("*.png"):
        group, kind, filename = card_parts(path, cards_dir)
        if kind not in kinds:
            continue
        if detachment is not None and group != detachment:
            continue
        found.append((
            group != "",
            detachment_order.get(group, len(detachment_order)),
            group,
            kind_order.get(kind, 99),
            filename.casefold(),
            path,
        ))
    return [item[-1] for item in sorted(found)]


def load_detachment_catalog(deck_slug: str) -> tuple[dict[str, str], dict[str, int]]:
    """Read canonical detachment display names and ordering from the faction export."""
    faction_slug = deck_slug
    for suffix in ("-special-moves", "-rules"):
        if faction_slug.endswith(suffix):
            faction_slug = faction_slug[:-len(suffix)]
            break
    source = ROOT / "data" / "stratagems" / f"{faction_slug}.json"
    if not source.is_file():
        return {}, {}
    with source.open(encoding="utf-8") as handle:
        data = json.load(handle)
    names: dict[str, str] = {}
    order: dict[str, int] = {}
    for index, detachment in enumerate(data.get("detachments", [])):
        name = str(detachment.get("name", "")).strip()
        if not name:
            continue
        key = slugify(name)
        names[key] = name
        order[key] = index
    return names, order


def load_card_detachment_names(
    cards_dir: pathlib.Path,
    detachment_names: dict[str, str],
) -> dict[str, str]:
    """Load a display detachment name for each indexed rendered card."""
    result: dict[str, str] = {}
    context_pattern = re.compile(
        r"^(?:Detachment Rule|Enhancement)\s*[–—-]\s*(.+)$",
        flags=re.IGNORECASE,
    )
    for index_file in cards_dir.glob("index*.json"):
        with index_file.open(encoding="utf-8") as handle:
            entries = json.load(handle)
        for entry in entries:
            relative = entry.get("file")
            if not relative:
                continue
            name = entry.get("detachment_name")
            if not name and entry.get("detachment"):
                detachment_key = str(entry["detachment"])
                name = detachment_names.get(
                    detachment_key,
                    detachment_key.replace("-", " ").title(),
                )
            if not name:
                context = str(entry.get("context", "")).strip()
                match = context_pattern.match(context)
                if match:
                    name = match.group(1).strip()
            if name:
                result[relative] = str(name)
    return result


def remove_stale_deck_outputs(output_dir: pathlib.Path, slug: str) -> None:
    """Remove obsolete JPEG/PNG sheets and backs before writing a fresh deck."""
    if not output_dir.exists():
        return
    for path in output_dir.iterdir():
        if not path.is_file():
            continue
        is_sheet = (
            path.stem.startswith(f"{slug}_")
            and path.suffix.lower() in {".jpg", ".png"}
        )
        if is_sheet or path.name in {
            "back.jpg", "back.png", f"{slug}.tts.json",
        }:
            path.unlink()


def load_card_titles(cards_dir: pathlib.Path) -> dict[str, str]:
    """Load display names from all generated card index files."""
    titles: dict[str, str] = {}
    for index_file in cards_dir.glob("index*.json"):
        with index_file.open(encoding="utf-8") as handle:
            entries = json.load(handle)
        for entry in entries:
            titles[entry["file"]] = entry["title"]
    return titles


def save_card_back(
    source_path: pathlib.Path,
    output_path: pathlib.Path,
    layout: DeckLayout,
    shape: str,
    image_format: str,
) -> None:
    """Create a correctly shaped derivative of the approved faction back.

    The original backs/<faction>.png is never modified. Square backs are padded
    without distortion. Landscape backs are first composed at landscape ratio,
    then rotated into the portrait texture cell used by TTS.
    """
    if not source_path.is_file():
        raise FileNotFoundError(f"faction back not found: {source_path}")

    with Image.open(source_path) as source:
        back = source.convert("RGB")
        target = (layout.card_width, layout.card_height)
        if shape == "landscape":
            landscape_target = (layout.card_height, layout.card_width)
            sample_points = [
                (0, 0), (back.width - 1, 0),
                (0, back.height - 1), (back.width - 1, back.height - 1),
            ]
            samples = [back.getpixel(point) for point in sample_points]
            background = tuple(
                round(statistics.median(sample[channel] for sample in samples))
                for channel in range(3)
            )
            result = ImageOps.pad(
                back, landscape_target, method=Image.Resampling.LANCZOS,
                color=background, centering=(0.5, 0.5),
            ).transpose(Image.Transpose.ROTATE_90)
        elif shape == "square":
            sample_points = [
                (0, 0), (back.width - 1, 0),
                (0, back.height - 1), (back.width - 1, back.height - 1),
            ]
            samples = [back.getpixel(point) for point in sample_points]
            background = tuple(
                round(statistics.median(sample[channel] for sample in samples))
                for channel in range(3)
            )
            result = ImageOps.pad(
                back, target, method=Image.Resampling.LANCZOS,
                color=background, centering=(0.5, 0.5),
            )
        else:
            result = back.resize(target, Image.Resampling.LANCZOS)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if image_format == "jpg":
        result.save(output_path, quality=92)
    else:
        result.save(output_path, optimize=True)


def build_deck(
    slug: str,
    cards_dir: pathlib.Path,
    output_dir: pathlib.Path,
    back_path: pathlib.Path,
    kinds: set[str],
    base_url: str,
    *,
    sheet_width: int = 4096,
    image_format: str = "png",
    shape: str = "portrait",
    detachment: str | None = None,
    detachment_order: dict[str, int] | None = None,
) -> pathlib.Path:
    """Build all image sheets, the correctly shaped back, and saved-object JSON."""
    if image_format not in {"jpg", "png"}:
        raise ValueError("image format must be jpg or png")
    layout = deck_layout(shape, sheet_width)
    detachment_names, canonical_order = load_detachment_catalog(slug)
    files = collect_card_files(
        cards_dir,
        kinds,
        detachment,
        detachment_order if detachment_order is not None else canonical_order,
    )
    if not files:
        selection = f" for detachment '{detachment}'" if detachment else ""
        raise SystemExit(
            f"no cards found in {cards_dir}{selection} for kinds {','.join(sorted(kinds))}; "
            "generate the cards first or check the faction slug and card folders"
        )

    titles = load_card_titles(cards_dir)
    card_detachments = load_card_detachment_names(cards_dir, detachment_names)
    output_dir.mkdir(parents=True, exist_ok=True)
    remove_stale_deck_outputs(output_dir, slug)
    deck_ids: list[int] = []
    contained_objects: list[dict] = []
    custom_decks: dict[str, dict] = {}

    for sheet_number, start in enumerate(range(0, len(files), layout.per_sheet), start=1):
        sheet = Image.new(
            "RGB", (layout.sheet_width, layout.sheet_height), (0, 0, 0),
        )
        chunk = files[start:start + layout.per_sheet]
        for index, card_path in enumerate(chunk):
            with Image.open(card_path) as source:
                card = source.convert("RGB")
                if shape == "landscape":
                    card = card.transpose(Image.Transpose.ROTATE_90)
                card = card.resize(
                    (layout.card_width, layout.card_height),
                    Image.Resampling.LANCZOS,
                )
            x = (index % layout.columns) * layout.card_width
            y = (index // layout.columns) * layout.card_height
            sheet.paste(card, (x, y))

            card_id = sheet_number * 100 + index
            deck_ids.append(card_id)
            relative = card_path.relative_to(cards_dir).as_posix()
            nickname = titles.get(relative, card_path.stem)
            detachment_name = card_detachments.get(relative)
            if not detachment_name:
                detachment_slug, _, _ = card_parts(card_path, cards_dir)
                if detachment_slug:
                    detachment_name = detachment_names.get(
                        detachment_slug,
                        detachment_slug.replace("-", " ").title(),
                    )
            if detachment_name:
                nickname = f"{nickname} [{detachment_name}]"
            contained_objects.append({
                "Name": "CardCustom",
                "Nickname": nickname,
                "CardID": card_id,
                "SidewaysCard": shape == "landscape",
                "Transform": {
                    "posX": 0, "posY": 0, "posZ": 0,
                    "rotX": 0, "rotY": 90 if shape == "landscape" else 180, "rotZ": 180,
                    "scaleX": 1, "scaleY": 1, "scaleZ": 1,
                },
            })

        filename = f"{slug}_{sheet_number:02d}.{image_format}"
        sheet_path = output_dir / filename
        if image_format == "jpg":
            sheet.save(sheet_path, quality=92)
        else:
            sheet.save(sheet_path, optimize=True)

        custom_decks[str(sheet_number)] = {
            "FaceURL": f"{base_url}/{filename}",
            "BackURL": f"{base_url}/back.{image_format}",
            "NumWidth": layout.columns,
            "NumHeight": layout.rows,
            "BackIsHidden": True,
            "UniqueBack": False,
            "Type": 0,
        }
        print(f"sheet {filename}: {len(chunk)} cards", flush=True)

    save_card_back(
        back_path, output_dir / f"back.{image_format}",
        layout, shape, image_format,
    )

    if slug.endswith("-special-moves"):
        deck_kind = "special moves"
        faction_name = slug.removesuffix("-special-moves")
    elif slug.endswith("-rules"):
        deck_kind = "rules"
        faction_name = slug.removesuffix("-rules")
    else:
        deck_kind = "stratagems"
        faction_name = slug

    if len(contained_objects) == 1:
        # TTS expects a standalone CardCustom object when there is only one card.
        # A DeckCustom containing one card does not reliably spawn from Saved Objects.
        single_card = dict(contained_objects[0])
        single_card["CustomDeck"] = custom_decks
        saved_object = {"ObjectStates": [single_card]}
    else:
        saved_object = {
            "ObjectStates": [{
                "Name": "DeckCustom",
                "Nickname": f"{faction_name} {deck_kind}",
                "SidewaysCard": shape == "landscape",
                "Transform": {
                    "posX": 0, "posY": 1, "posZ": 0,
                    "rotX": 0, "rotY": 90 if shape == "landscape" else 180, "rotZ": 180,
                    "scaleX": 1, "scaleY": 1, "scaleZ": 1,
                },
                "DeckIDs": deck_ids,
                "CustomDeck": custom_decks,
                "ContainedObjects": contained_objects,
            }]
        }
    json_path = output_dir / f"{slug}.tts.json"
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(saved_object, handle, indent=1, ensure_ascii=False)

    print(f"{len(files)} cards, {len(custom_decks)} sheet(s) -> {output_dir}")
    return json_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("slug")
    parser.add_argument("--base-url", default="https://CHANGE.ME/decks")
    parser.add_argument("--sheet-width", type=int, default=4096)
    parser.add_argument("--format", default="png", choices=["png", "jpg"])
    parser.add_argument("--cards", default=None)
    parser.add_argument("--back", default=None)
    parser.add_argument("--kinds", default="stratagems")
    parser.add_argument("--detachment", default=None)
    parser.add_argument(
        "--shape", "--card-shape", dest="shape",
        default="portrait", choices=["portrait", "square", "landscape"],
        help="high-detail portrait/sideways 5x3, square 5x5, or sideways-landscape deck",
    )
    args = parser.parse_args()

    cards_dir = pathlib.Path(args.cards) if args.cards else ROOT / "cards" / args.slug
    back_path = ROOT / "backs" / f"{args.back or args.slug}.png"
    output_dir = deck_output_directory(args.slug)
    kinds = (
        {"army-rule", "special-move-types", "detachment-rule", "stratagems", "enhancements"}
        if args.kinds == "all"
        else {kind.strip() for kind in args.kinds.split(",") if kind.strip()}
    )
    build_deck(
        args.slug,
        cards_dir,
        output_dir,
        back_path,
        kinds,
        args.base_url,
        sheet_width=args.sheet_width,
        image_format=args.format,
        shape=args.shape,
        detachment=args.detachment,
    )


if __name__ == "__main__":
    main()

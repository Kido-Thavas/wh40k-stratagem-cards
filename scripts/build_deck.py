#!/usr/bin/env python3
"""Build TTS decks from rendered faction cards.

Portrait decks use a 10x7 sheet (69 cards; the last slot is reserved).
Square decks use a 7x7 sheet (48 cards; the last slot is reserved), producing
a 4095x4095 sheet at the default 4096px width.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import statistics
from dataclasses import dataclass

from PIL import Image, ImageOps

from common import ROOT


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
    """Return exact TTS tile and sheet geometry for portrait or square cards."""
    if sheet_width < 700:
        raise ValueError("sheet width must be at least 700 pixels")
    if shape == "portrait":
        columns, rows, ratio = 10, 7, 252 / 180
    elif shape == "square":
        columns, rows, ratio = 7, 7, 1.0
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
) -> list[pathlib.Path]:
    """Find and consistently order PNGs matching the requested deck kinds."""
    order = {
        "army-rule": 0,
        "special-move-types": 1,
        "detachment-rule": 2,
        "stratagems": 3,
        "enhancements": 4,
    }
    found = []
    for path in cards_dir.rglob("*.png"):
        group, kind, filename = card_parts(path, cards_dir)
        if kind not in kinds:
            continue
        if detachment is not None and group != detachment:
            continue
        found.append((group != "", group, order.get(kind, 99), filename, path))
    return [item[-1] for item in sorted(found)]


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

    The original backs/<faction>.png is never modified. Square move decks
    contain the complete portrait artwork centered on a sampled background,
    avoiding distortion or cropping of the emblem, frame, or faction name.
    """
    if not source_path.is_file():
        raise FileNotFoundError(f"faction back not found: {source_path}")

    with Image.open(source_path) as source:
        back = source.convert("RGB")
        target = (layout.card_width, layout.card_height)
        if shape == "square":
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
    image_format: str = "jpg",
    shape: str = "portrait",
    detachment: str | None = None,
) -> pathlib.Path:
    """Build all image sheets, the correctly shaped back, and saved-object JSON."""
    if image_format not in {"jpg", "png"}:
        raise ValueError("image format must be jpg or png")
    layout = deck_layout(shape, sheet_width)
    files = collect_card_files(cards_dir, kinds, detachment)
    if not files:
        selection = f" for detachment '{detachment}'" if detachment else ""
        raise SystemExit(
            f"no cards found in {cards_dir}{selection} for kinds {','.join(sorted(kinds))}; "
            "generate the cards first or check the faction slug and card folders"
        )

    titles = load_card_titles(cards_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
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
                card = source.convert("RGB").resize(
                    (layout.card_width, layout.card_height),
                    Image.Resampling.LANCZOS,
                )
            x = (index % layout.columns) * layout.card_width
            y = (index // layout.columns) * layout.card_height
            sheet.paste(card, (x, y))

            card_id = sheet_number * 100 + index
            deck_ids.append(card_id)
            relative = card_path.relative_to(cards_dir).as_posix()
            contained_objects.append({
                "Name": "CardCustom",
                "Nickname": titles.get(relative, card_path.stem),
                "CardID": card_id,
                "Transform": {
                    "posX": 0, "posY": 0, "posZ": 0,
                    "rotX": 0, "rotY": 180, "rotZ": 180,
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

    saved_object = {
        "ObjectStates": [{
            "Name": "DeckCustom",
            "Nickname": f"{faction_name} {deck_kind}",
            "Transform": {
                "posX": 0, "posY": 1, "posZ": 0,
                "rotX": 0, "rotY": 180, "rotZ": 180,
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
        handle.write("\\n")

    print(f"{len(files)} cards, {len(custom_decks)} sheet(s) -> {output_dir}")
    return json_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("slug")
    parser.add_argument("--base-url", default="https://CHANGE.ME/decks")
    parser.add_argument("--sheet-width", type=int, default=4096)
    parser.add_argument("--format", default="jpg", choices=["jpg", "png"])
    parser.add_argument("--cards", default=None)
    parser.add_argument("--back", default=None)
    parser.add_argument("--kinds", default="stratagems")
    parser.add_argument("--detachment", default=None)
    parser.add_argument(
        "--shape", "--card-shape", dest="shape",
        default="portrait", choices=["portrait", "square"],
        help="portrait 10x7 deck or square 7x7 deck",
    )
    args = parser.parse_args()

    cards_dir = pathlib.Path(args.cards) if args.cards else ROOT / "cards" / args.slug
    back_path = ROOT / "backs" / f"{args.back or args.slug}.png"
    output_dir = ROOT / "decks" / args.slug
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

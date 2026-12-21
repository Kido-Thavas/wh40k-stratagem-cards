"""Measured landscape-card renderer for Wahapedia Special Move Types."""
from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image, ImageDraw, ImageFont


REGULAR = (
    "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/RobotoCondensed-Regular.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf",
    "C:/Windows/Fonts/arial.ttf",
)
BOLD = (
    "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/RobotoCondensed-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)
TITLE = (
    "/usr/share/fonts/truetype/noto/NotoSansDisplay-ExtraCondensedBlack.ttf",
    "/usr/share/fonts/truetype/paratype/PTN77F.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)

PAGE = (41, 41, 41)
PANEL = (40, 40, 40)
PANEL_TEXT = (225, 225, 225)
LABEL_TEXT = (244, 244, 240)
TITLE_STRIP = (218, 218, 218)
DISTANCE = (100, 122, 131)
DIVIDER = (211, 213, 211)
ACCENT = (126, 132, 240)
RAIL_BASE = (86, 27, 33)


@dataclass(frozen=True)
class SectionLayout:
    font_size: int
    line_height: int
    row_heights: tuple[int, ...]
    required_heights: tuple[int, ...]


@dataclass(frozen=True)
class IntroLayout:
    font_size: int
    line_height: int
    block_heights: tuple[int, ...]
    padding: int
    block_gap: int
    required_height: int


def _font(candidates: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont:
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    raise OSError(f"could not load any font candidate: {candidates}")


def _wrap(
    text: str,
    regular: ImageFont.FreeTypeFont,
    bold: ImageFont.FreeTypeFont,
    max_width: int,
    draw: ImageDraw.ImageDraw,
) -> list[list[tuple[str, bool, bool]]]:
    """Wrap bold and accent-marked text while keeping its formatting."""
    tokens: list[tuple[str, bool, bool]] = []
    bold_on = False
    accent_on = False
    for part in re.split(r"(\*\*|\[\[|\]\])", text):
        if part == "**":
            bold_on = not bold_on
        elif part == "[[":
            accent_on = True
        elif part == "]]":
            accent_on = False
        elif part:
            tokens.extend(
                (word, bold_on, accent_on)
                for word in re.findall(r"\S+|\s+", part)
            )

    lines: list[list[tuple[str, bool, bool]]] = [[]]
    line_width = 0
    for word, is_bold, is_accent in tokens:
        selected = bold if is_bold else regular
        word_width = draw.textlength(word, font=selected)
        if word.isspace():
            if lines[-1]:
                lines[-1].append((word, is_bold, is_accent))
                line_width += word_width
            continue
        if line_width + word_width > max_width and lines[-1]:
            lines.append([])
            line_width = 0
        lines[-1].append((word, is_bold, is_accent))
        line_width += word_width
    return lines


def _draw_inline(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    max_width: int,
    regular: ImageFont.FreeTypeFont,
    bold: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
    line_height: int,
    *,
    bullet: bool = False,
) -> int:
    indent = max(10, line_height // 2)
    lines = _wrap(
        text, regular, bold,
        max_width - (indent if bullet else 0), draw,
    )
    for index, line in enumerate(lines):
        cursor_x = x
        if bullet and index == 0:
            dot = max(6, line_height // 8)
            draw.rectangle(
                (x, y + line_height // 3, x + dot, y + line_height // 3 + dot),
                fill=color,
            )
            cursor_x += indent
        for word, is_bold, is_accent in line:
            selected = bold if is_bold else regular
            draw.text(
                (cursor_x, y), word, font=selected,
                fill=ACCENT if is_accent else color,
            )
            cursor_x += draw.textlength(word, font=selected)
        y += line_height
    return y


def _section_weight(label: str, content: tuple[str, ...]) -> float:
    weights = {
        "SET-UP DISTANCE": 0.072,
        "MAXIMUM DISTANCE": 0.072,
        "ELIGIBLE IF": 0.237,
        "EFFECT": 0.082,
        "WHILE MOVING": 0.124,
        "AFTER MOVING": 0.132,
        "WHEN": 0.12,
        "TARGET": 0.10,
    }
    return weights.get(label, max(0.075, 0.038 * max(1, len(content))))


def calculate_section_layout(
    sections: Iterable[tuple[str, tuple[str, ...]]],
    body_height: int,
    text_width: int,
    card_height: int,
    draw: ImageDraw.ImageDraw,
) -> SectionLayout:
    """Measure every wrapped line and allocate enough space before drawing.

    Reference proportions are used for the distance band and section spacing.
    If the content needs more room, the font steps down slightly before any
    section is allowed to overlap another section.
    """
    sections = tuple(sections)
    if not sections:
        raise ValueError("a special move must contain at least one rule section")

    weights = [_section_weight(label, content) for label, content in sections]
    total_weight = sum(weights)
    for scale in (1.0, 0.96, 0.92, 0.88, 0.84, 0.80, 0.76, 0.72):
        font_size = max(16, round(card_height * 0.043 * scale))
        regular = _font(REGULAR, font_size)
        bold = _font(BOLD, font_size)
        label_font = _font(BOLD, round(font_size * 1.08))
        line_height = round(card_height * 0.055 * scale)
        top_pad = round(card_height * 0.012)
        bottom_pad = round(card_height * 0.012)
        heading_gap = round(card_height * 0.010)
        block_gap = round(card_height * 0.007)
        required: list[int] = []

        for label, content in sections:
            if label in {"SET-UP DISTANCE", "MAXIMUM DISTANCE"}:
                value = " ".join(content).strip()
                lines = _wrap(
                    f"**{label}:** {value}".strip(),
                    regular, label_font, text_width, draw,
                )
                needed = top_pad + max(1, len(lines)) * line_height + bottom_pad
            elif label == "ELIGIBLE IF":
                needed = top_pad + line_height + heading_gap + bottom_pad
                for block in content:
                    bullet = block.startswith("• ")
                    value = block[2:] if bullet else block
                    lines = _wrap(
                        value, regular, bold,
                        text_width - (line_height // 2 if bullet else 0), draw,
                    )
                    needed += max(1, len(lines)) * line_height + block_gap
            else:
                needed = top_pad + bottom_pad
                for index, block in enumerate(content):
                    value = (f"**{label}:** " if index == 0 else "") + block
                    lines = _wrap(value, regular, bold, text_width, draw)
                    needed += max(1, len(lines)) * line_height
                    if index < len(content) - 1:
                        needed += block_gap
            required.append(needed)

        total_required = sum(required)
        if total_required <= body_height:
            spare = body_height - total_required
            extras = [round(spare * weight / total_weight) for weight in weights]
            row_heights = [need + extra for need, extra in zip(required, extras)]
            if row_heights:
                row_heights[-1] = body_height - sum(row_heights[:-1])
            return SectionLayout(
                font_size=font_size,
                line_height=line_height,
                row_heights=tuple(row_heights),
                required_heights=tuple(required),
            )

    raise ValueError(
        "Special Move Types text is too long to fit legibly on one landscape card; "
        "split this move into two cards instead of allowing text to overlap."
    )


def calculate_intro_layout(
    intro: Iterable[str],
    available_height: int,
    text_width: int,
    card_height: int,
    draw: ImageDraw.ImageDraw,
) -> IntroLayout | None:
    """Measure shared introductory text without overlap with the rule sections."""
    blocks = tuple(block for block in intro if block.strip())
    if not blocks:
        return None

    for scale in (1.0, 0.94, 0.88, 0.82, 0.76, 0.70):
        font_size = max(15, round(card_height * 0.030 * scale))
        line_height = max(font_size + 2, round(card_height * 0.038 * scale))
        padding = max(5, round(card_height * 0.012 * scale))
        block_gap = max(3, round(card_height * 0.006 * scale))
        regular = _font(REGULAR, font_size)
        bold = _font(BOLD, font_size)
        block_heights = tuple(
            max(1, len(_wrap(block, regular, bold, text_width, draw))) * line_height
            for block in blocks
        )
        required_height = padding * 2 + sum(block_heights) + block_gap * max(0, len(blocks) - 1)
        if required_height <= available_height:
            return IntroLayout(
                font_size=font_size,
                line_height=line_height,
                block_heights=block_heights,
                padding=padding,
                block_gap=block_gap,
                required_height=required_height,
            )

    raise ValueError(
        "Special Move Types introduction is too long for the landscape card; "
        "shorten or split the introduction rather than dropping its text."
    )


def _stable_seed(value: str) -> int:
    seed = 2166136261
    for char in value:
        seed = ((seed ^ ord(char)) * 16777619) & 0xFFFFFFFF
    return seed


def _draw_rail(
    image: Image.Image,
    box: tuple[int, int, int, int],
    seed_text: str = "",
) -> None:
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    seed = _stable_seed(seed_text)
    rng = np.random.default_rng(seed)
    variation = np.zeros((height, width), dtype=np.float32)
    for cell_size, strength in (
        (width * 0.70, 17.0),
        (width * 0.24, 11.0),
        (width * 0.075, 6.0),
    ):
        cell_size = max(2, round(cell_size))
        shape = (
            max(2, math.ceil(height / cell_size) + 1),
            max(2, math.ceil(width / cell_size) + 1),
        )
        field = rng.normal(128, 34, size=shape).clip(0, 255).astype(np.uint8)
        layer = Image.fromarray(field).resize(
            (width, height), Image.Resampling.BICUBIC,
        )
        variation += (np.asarray(layer, dtype=np.float32) - 128) / 34 * strength
    variation += rng.normal(0, 3.0, size=(height, width))
    x_gradient = np.linspace(-1, 1, width, dtype=np.float32)[None, :]
    y_gradient = np.linspace(0, 2 * math.pi, height, dtype=np.float32)[:, None]
    variation += -4.0 * np.abs(x_gradient) + 2.5 * np.cos(y_gradient)
    base = np.asarray(RAIL_BASE, dtype=np.float32)
    color_shift = variation[:, :, None] * np.array((2.3, 1.25, 1.3))
    pixels = np.clip(base + color_shift, 0, 255).astype(np.uint8)
    rail = Image.fromarray(pixels)

    motif = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    pattern = ImageDraw.Draw(motif)
    motif_rng = random.Random(seed ^ 0x5EED)
    line_width = max(1, round(width * 0.004))
    grid_step = max(5, round(width * 0.055))

    def warped_line(points, color, stroke):
        pattern.line(points, fill=color, width=stroke, joint="curve")

    for x in range(-grid_step, width + grid_step, grid_step):
        points = []
        for y in range(-grid_step, height + grid_step, grid_step):
            points.append((
                x + motif_rng.randint(-grid_step // 3, grid_step // 3),
                y,
            ))
        alpha = motif_rng.randint(58, 112)
        color = motif_rng.choice(((190, 75, 78, alpha), (37, 18, 22, alpha)))
        warped_line(points, color, motif_rng.choice((line_width, line_width * 2)))

    for y in range(-grid_step, height + grid_step, grid_step):
        points = []
        for x in range(-grid_step, width + grid_step, grid_step):
            points.append((
                x,
                y + motif_rng.randint(-grid_step // 3, grid_step // 3),
            ))
        alpha = motif_rng.randint(48, 100)
        color = motif_rng.choice(((176, 67, 73, alpha), (35, 17, 21, alpha)))
        warped_line(points, color, motif_rng.choice((line_width, line_width * 2)))

    for _ in range(round(width * 0.16)):
        start = (
            motif_rng.randint(-width // 2, width),
            motif_rng.randint(-height // 4, height),
        )
        end = (
            start[0] + motif_rng.randint(-width // 2, width // 2),
            start[1] + motif_rng.randint(-height // 7, height // 7),
        )
        bend = motif_rng.randint(-grid_step, grid_step)
        points = []
        for step in range(9):
            t = step / 8
            x = start[0] + (end[0] - start[0]) * t
            y = start[1] + (end[1] - start[1]) * t + math.sin(t * math.pi) * bend
            points.append((round(x), round(y)))
        color = motif_rng.choice(((220, 92, 96, 95), (28, 12, 16, 110)))
        warped_line(points, color, motif_rng.choice((line_width, line_width * 2, line_width * 3)))
    rail = Image.alpha_composite(rail.convert("RGBA"), motif).convert("RGB")
    image.paste(rail, (x0, y0))

    draw = ImageDraw.Draw(image)
    white = (238, 241, 229)
    cx = (x0 + x1) // 2
    top = y0 + round(height * 0.025)
    glyph_width = round(width * 0.51)
    arrow_height = round(height * 0.12)
    stem = round(glyph_width * 0.50)
    arrow = [
        (cx, top),
        (cx + glyph_width // 2, top + round(arrow_height * 0.52)),
        (cx + stem // 2, top + round(arrow_height * 0.52)),
        (cx + stem // 2, top + arrow_height),
        (cx - stem // 2, top + arrow_height),
        (cx - stem // 2, top + round(arrow_height * 0.52)),
        (cx - glyph_width // 2, top + round(arrow_height * 0.52)),
    ]
    draw.polygon(arrow, fill=white)
    radius = round(width * 0.25)
    circle_y = top + round(arrow_height * 1.46) + radius
    draw.ellipse(
        (cx - radius, circle_y - radius, cx + radius, circle_y + radius),
        fill=white,
    )


def _draw_header(image: Image.Image, move_title: str, number: str) -> None:
    width, height = image.size
    draw = ImageDraw.Draw(image)
    header = [
        (round(width * 0.008), round(height * 0.018)),
        (round(width * 0.972), round(height * 0.018)),
        (round(width * 0.992), round(height * 0.045)),
        (round(width * 0.992), round(height * 0.118)),
        (round(width * 0.008), round(height * 0.118)),
    ]
    draw.polygon(header, fill=TITLE_STRIP)
    margin = round(width * 0.020)
    title_size = round(height * 0.058)
    title_font = _font(TITLE, title_size)
    title = move_title.upper().strip()
    title_limit = width * 0.96 - margin * 2
    number_font = _font(REGULAR, round(height * 0.038))
    number_width = draw.textlength(number, font=number_font) if number else 0
    while (
        draw.textlength(title, font=title_font) + number_width > title_limit * 0.9
        and title_size > round(height * 0.038)
    ):
        title_size -= 1
        title_font = _font(TITLE, title_size)

    title_y = round(height * 0.047)
    draw.text((margin, title_y), title, font=title_font, fill=(10, 10, 10))
    if number:
        number_x = margin + draw.textlength(title, font=title_font) + round(width * 0.012)
        if number_x + number_width <= width * 0.96:
            draw.text((number_x, title_y + round(height * 0.014)), number, font=number_font, fill=(20, 20, 20))


def render_special_move_card(move, output: str | Path, *, height: int = 4096) -> Path:
    """Render a landscape Special Move card in the supplied reference style."""
    if height < 1024:
        raise ValueError("landscape special-move cards require at least 1024 pixels high")

    width = round(height * 252 / 180)
    image = Image.new("RGB", (width, height), PAGE)
    _draw_header(image, move.title, move.number)
    draw = ImageDraw.Draw(image)

    left_x = round(width * 0.008)
    left_right = round(width * 0.824)
    rail_left = round(width * 0.835)
    rail_right = round(width * 0.992)
    body_top = round(height * 0.128)
    body_bottom = round(height * 0.992)
    body_height = body_bottom - body_top
    body_margin = round(width * 0.020)
    text_width = left_right - left_x - body_margin * 2 - round(width * 0.014)

    draw.rectangle((left_x, body_top, left_right, body_bottom), fill=PANEL)
    _draw_rail(
        image, (rail_left, body_top, rail_right, body_bottom),
        f"{move.title}:{move.number}",
    )
    draw = ImageDraw.Draw(image)
    draw.rectangle(
        (left_right, body_top, rail_left - 1, body_bottom),
        fill=DIVIDER,
    )

    intro_blocks = tuple(block for block in move.intro if block.strip())
    intro_layout = calculate_intro_layout(
        intro_blocks, round(body_height * 0.28), text_width, height, draw,
    )
    sections_top = body_top
    if intro_layout is not None:
        intro_regular = _font(REGULAR, intro_layout.font_size)
        intro_bold = _font(BOLD, intro_layout.font_size)
        intro_y = body_top + intro_layout.padding
        for block, block_height in zip(intro_blocks, intro_layout.block_heights):
            _draw_inline(
                draw, block, left_x + body_margin, intro_y, text_width,
                intro_regular, intro_bold, PANEL_TEXT, intro_layout.line_height,
                bullet=block.startswith("• "),
            )
            intro_y += block_height + intro_layout.block_gap
        sections_top = body_top + intro_layout.required_height + round(height * 0.006)
        separator_y = sections_top - round(height * 0.003)
        draw.line(
            (left_x + body_margin, separator_y, left_right - body_margin, separator_y),
            fill=DIVIDER, width=max(1, round(height * 0.001)),
        )

    section_height = body_bottom - sections_top
    plan = calculate_section_layout(
        move.sections, section_height, text_width, height, draw,
    )
    regular = _font(REGULAR, plan.font_size)
    bold = _font(BOLD, plan.font_size)
    label_font = _font(BOLD, round(plan.font_size * 1.08))
    top_pad = round(height * 0.018)
    heading_gap = round(height * 0.014)
    block_gap = round(height * 0.010)
    y = sections_top

    for index, (label, content) in enumerate(move.sections):
        row_top = y
        row_bottom = row_top + plan.row_heights[index]
        if label in {"SET-UP DISTANCE", "MAXIMUM DISTANCE"}:
            draw.rectangle((left_x, row_top, left_right, row_bottom), fill=DISTANCE)
            value = " ".join(content).strip()
            value_text = f"**{label}:** {value}".strip()
            lines = _wrap(value_text, regular, label_font, text_width, draw)
            text_y = row_top + max(0, (row_bottom - row_top - len(lines) * plan.line_height) // 2)
            _draw_inline(
                draw, value_text, left_x + body_margin, text_y, text_width,
                regular, label_font, LABEL_TEXT, plan.line_height,
            )
        elif label == "ELIGIBLE IF":
            text_y = row_top + top_pad
            draw.text(
                (left_x + body_margin, text_y),
                "ELIGIBLE IF:", font=label_font, fill=LABEL_TEXT,
            )
            text_y += plan.line_height + heading_gap
            for block in content:
                bullet = block.startswith("• ")
                value = block[2:] if bullet else block
                text_y = _draw_inline(
                    draw, value, left_x + body_margin, text_y, text_width,
                    regular, bold, PANEL_TEXT, plan.line_height, bullet=bullet,
                )
                text_y += block_gap
        else:
            text_y = row_top + top_pad
            for block_index, block in enumerate(content):
                value = (f"**{label}:** " if block_index == 0 else "") + block
                text_y = _draw_inline(
                    draw, value, left_x + body_margin, text_y, text_width,
                    regular, bold, PANEL_TEXT, plan.line_height,
                )
                if block_index < len(content) - 1:
                    text_y += block_gap

        if index < len(move.sections) - 1:
            draw.line(
                (left_x, row_bottom, left_right, row_bottom),
                fill=DIVIDER, width=max(1, round(height * 0.001)),
            )
        y = row_bottom

    # Thin edge keeps the card bounded when TTS displays it on a dark table.
    draw.rectangle((0, 0, width - 1, height - 1), outline=(210, 210, 205), width=max(1, round(height * 0.001)))
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)
    return Path(output)

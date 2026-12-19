"""Measured square-card renderer for Wahapedia Special Move Types."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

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
HEADER = (
    "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/RobotoCondensed-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)
TITLE = (
    "/usr/share/fonts/truetype/noto/NotoSansDisplay-ExtraCondensedBlack.ttf",
    "/usr/share/fonts/truetype/paratype/PTN77F.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)

PAGE = (41, 41, 41)
PANEL = (40, 40, 40)
PANEL_TEXT = (225, 225, 225)
LABEL_TEXT = (244, 244, 240)
BANNER = (76, 94, 93)
TITLE_STRIP = (218, 218, 218)
DISTANCE = (100, 122, 131)
DIVIDER = (211, 213, 211)
ACCENT = (126, 132, 240)
RAIL_BASE = (67, 43, 46)
RAIL_DARK = (47, 34, 38)
RAIL_LINE = (110, 68, 72)


@dataclass(frozen=True)
class SectionLayout:
    font_size: int
    line_height: int
    row_heights: tuple[int, ...]
    required_heights: tuple[int, ...]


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
        font_size = max(16, round(card_height * 0.0258 * scale))
        regular = _font(REGULAR, font_size)
        bold = _font(BOLD, font_size)
        label_font = _font(BOLD, round(font_size * 1.08))
        line_height = round(card_height * 0.043 * scale)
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
        "Special Move Types text is too long to fit legibly on one square card; "
        "split this move into two cards instead of allowing text to overlap."
    )


def _draw_rail(image: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    rail = Image.new("RGB", (width, height), RAIL_BASE)
    pattern = ImageDraw.Draw(rail)
    step = max(16, round(width * 0.30))
    for offset in range(-height, width + height, step):
        pattern.line(
            (offset, 0, offset - height, height),
            fill=RAIL_DARK, width=max(2, round(width * 0.018)),
        )
        pattern.line(
            (offset, 0, offset + height, height),
            fill=RAIL_LINE, width=max(1, round(width * 0.012)),
        )
    for row in range(-step, height + step, step * 2):
        for col in range(-step, width + step, step * 2):
            pattern.line(
                (col, row, col + step, row + step),
                fill=(83, 53, 58), width=max(1, round(width * 0.01)),
            )
            pattern.line(
                (col + step, row + step, col, row + step * 2),
                fill=(83, 53, 58), width=max(1, round(width * 0.01)),
            )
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
        (round(width * 0.007), round(height * 0.018)),
        (round(width * 0.982), round(height * 0.018)),
        (round(width * 0.995), round(height * 0.035)),
        (round(width * 0.995), round(height * 0.094)),
        (round(width * 0.007), round(height * 0.094)),
    ]
    draw.polygon(header, fill=BANNER)

    header_font = _font(HEADER, round(height * 0.037))
    layer = Image.new(
        "RGBA", (round(width * 0.58), round(height * 0.055)),
        (0, 0, 0, 0),
    )
    ImageDraw.Draw(layer).text(
        (0, 0), "SPECIAL MOVE TYPES",
        font=header_font, fill=(239, 241, 235, 255),
    )
    bounds = layer.getbbox()
    glyph = layer.crop(bounds)
    glyph = glyph.resize(
        (round(glyph.width * 0.89), glyph.height),
        Image.Resampling.LANCZOS,
    )
    image.paste(
        glyph, (round(width * 0.018), round(height * 0.030) + bounds[1]), glyph,
    )

    draw = ImageDraw.Draw(image)
    left_x = round(width * 0.008)
    panel_right = round(width * 0.824)
    margin = round(width * 0.020)
    title_top = round(height * 0.258)
    title_bottom = round(height * 0.347)
    title_strip = [
        (left_x, title_top),
        (round(width * 0.981), title_top),
        (round(width * 0.995), round(height * 0.285)),
        (round(width * 0.995), title_bottom),
        (left_x, title_bottom),
    ]
    draw.polygon(title_strip, fill=TITLE_STRIP)

    title_size = round(height * 0.043)
    title_font = _font(TITLE, title_size)
    title = move_title.upper()
    title_limit = panel_right - margin * 2
    while (
        draw.textlength(title, font=title_font) > title_limit * 0.83
        and title_size > round(height * 0.026)
    ):
        title_size -= 1
        title_font = _font(TITLE, title_size)

    title_layer = Image.new(
        "RGBA", (max(2, round(title_limit * 1.5)), round(height * 0.07)),
        (0, 0, 0, 0),
    )
    ImageDraw.Draw(title_layer).text(
        (0, 0), title, font=title_font, fill=(10, 10, 10, 255),
    )
    title_bounds = title_layer.getbbox()
    title_glyph = title_layer.crop(title_bounds)
    title_width = round(title_glyph.width * 0.82)
    title_glyph = title_glyph.resize(
        (title_width, title_glyph.height), Image.Resampling.LANCZOS,
    )
    image.paste(
        title_glyph,
        (margin, round(height * 0.276) + title_bounds[1]),
        title_glyph,
    )

    if number:
        draw = ImageDraw.Draw(image)
        number_font = _font(REGULAR, round(height * 0.025))
        number_x = margin + title_width + round(width * 0.012)
        if number_x + draw.textlength(number, font=number_font) <= panel_right - margin:
            draw.text(
                (number_x, round(height * 0.282)),
                number, font=number_font, fill=(20, 20, 20),
            )


def render_special_move_card(move, output: str | Path, *, height: int = 4096) -> Path:
    """Render a TTS-ready square card that follows the supplied reference."""
    if height < 1024:
        raise ValueError("square special-move cards require at least 1024 pixels")

    width = height
    image = Image.new("RGB", (width, height), PAGE)
    _draw_header(image, move.title, move.number)
    draw = ImageDraw.Draw(image)

    # The introduction uses the full card width, as in the supplied reference.
    margin = round(width * 0.020)
    intro_top = round(height * 0.128)
    title_top = round(height * 0.258)
    intro_layout = None
    for scale in (1.0, 0.95, 0.90, 0.85, 0.80):
        size = max(18, round(height * 0.0225 * scale))
        line_height = round(height * 0.041 * scale)
        regular, bold = _font(REGULAR, size), _font(BOLD, size)
        y = intro_top
        for block in move.intro:
            lines = _wrap(block, regular, bold, width - margin * 2, draw)
            y += max(1, len(lines)) * line_height
        if y <= title_top - round(height * 0.018):
            intro_layout = (regular, bold, line_height, size)
            break
    if intro_layout is None:
        raise ValueError("Special Move Types introduction does not fit above the title strip")

    intro_regular, intro_bold, intro_line_height, _ = intro_layout
    intro_y = intro_top
    for block in move.intro:
        intro_y = _draw_inline(
            draw, block, margin, intro_y, width - margin * 2,
            intro_regular, intro_bold, (223, 223, 223), intro_line_height,
            bullet=block.startswith("• "),
        )

    left_x = round(width * 0.008)
    left_right = round(width * 0.824)
    rail_left = round(width * 0.835)
    rail_right = round(width * 0.992)
    body_top = round(height * 0.347)
    body_bottom = round(height * 0.992)
    body_height = body_bottom - body_top
    body_margin = round(width * 0.020)
    text_width = left_right - left_x - body_margin * 2 - round(width * 0.014)

    draw.rectangle((left_x, body_top, left_right, body_bottom), fill=PANEL)
    _draw_rail(image, (rail_left, body_top, rail_right, body_bottom))
    draw = ImageDraw.Draw(image)
    draw.rectangle(
        (left_right, body_top, rail_left - 1, body_bottom),
        fill=DIVIDER,
    )

    plan = calculate_section_layout(
        move.sections, body_height, text_width, height, draw,
    )
    regular = _font(REGULAR, plan.font_size)
    bold = _font(BOLD, plan.font_size)
    label_font = _font(BOLD, round(plan.font_size * 1.08))
    top_pad = round(height * 0.012)
    heading_gap = round(height * 0.010)
    block_gap = round(height * 0.007)
    y = body_top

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

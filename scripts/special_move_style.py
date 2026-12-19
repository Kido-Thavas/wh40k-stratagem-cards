"""Pillow renderer for Wahapedia Special Move Types, matching the supplied layout."""
from __future__ import annotations

import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


REGULAR = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/RobotoCondensed-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf",
    "C:/Windows/Fonts/arial.ttf",
)
BOLD = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/RobotoCondensed-Bold.ttf",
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
PANEL_TEXT = (220, 220, 220)
LABEL_TEXT = (239, 239, 239)
BANNER = (76, 94, 93)
DISTANCE = (100, 122, 131)
DIVIDER = (211, 213, 211)
ACCENT = (119, 125, 224)
RAIL_BASE = (67, 43, 46)
RAIL_DARK = (47, 34, 38)
RAIL_LINE = (110, 68, 72)


def _font(candidates: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont:
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    raise OSError(f"could not load any font candidate: {candidates}")


def _wrap(text: str, regular: ImageFont.FreeTypeFont, bold: ImageFont.FreeTypeFont,
          max_width: int, draw: ImageDraw.ImageDraw) -> list[list[tuple[str, bool, bool]]]:
    tokens: list[tuple[str, bool, bool]] = []
    bold_on = False
    accent_depth = 0
    for part in re.split(r"(\*\*|\[\[|\]\])", text):
        if part == "**":
            bold_on = not bold_on
        elif part == "[[":
            accent_depth += 1
        elif part == "]]":
            accent_depth = max(0, accent_depth - 1)
        elif part:
            tokens.extend((word, bold_on, accent_depth > 0) for word in re.findall(r"\S+|\s+", part))
    lines: list[list[tuple[str, bool, bool]]] = [[]]
    line_width = 0
    for word, is_bold, is_accent in tokens:
        selected = bold if is_bold else regular
        word_width = draw.textlength(word, font=selected)
        if word.isspace():
            if lines[-1]:
                lines[-1].append((word, is_bold, is_accent))
                line_width += word_width
        else:
            if line_width + word_width > max_width and lines[-1]:
                lines.append([])
                line_width = 0
            lines[-1].append((word, is_bold, is_accent))
            line_width += word_width
    return lines


def _draw_inline(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, max_width: int,
                 regular: ImageFont.FreeTypeFont, bold: ImageFont.FreeTypeFont,
                 color: tuple[int, int, int], line_height: int,
                 *, bullet: bool = False) -> int:
    indent = line_height // 2
    lines = _wrap(text, regular, bold, max_width - (indent if bullet else 0), draw)
    for index, line in enumerate(lines):
        cursor_x = x
        if bullet and index == 0:
            dot = max(4, line_height // 7)
            draw.rectangle((x, y + line_height // 3, x + dot, y + line_height // 3 + dot), fill=color)
            cursor_x += indent
        for word, is_bold, is_accent in line:
            font = bold if is_bold else regular
            draw.text((cursor_x, y), word, font=font, fill=ACCENT if is_accent else color)
            cursor_x += draw.textlength(word, font=font)
        y += line_height
    return y


def _draw_rail(image: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    rail = Image.new("RGB", (width, height), RAIL_BASE)
    pattern = ImageDraw.Draw(rail)
    step = max(16, round(width * 0.30))
    for offset in range(-height, width + height, step):
        pattern.line((offset, 0, offset - height, height), fill=RAIL_DARK, width=max(2, round(width * 0.018)))
        pattern.line((offset, 0, offset + height, height), fill=RAIL_LINE, width=max(1, round(width * 0.012)))
    for row in range(-step, height + step, step * 2):
        for col in range(-step, width + step, step * 2):
            pattern.line((col, row, col + step, row + step), fill=(83, 53, 58), width=max(1, round(width * 0.01)))
            pattern.line((col + step, row + step, col, row + step * 2), fill=(83, 53, 58), width=max(1, round(width * 0.01)))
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
    draw.ellipse((cx - radius, circle_y - radius, cx + radius, circle_y + radius), fill=white)


def render_special_move_card(move, output: str | Path, *, height: int = 4096) -> Path:
    """Render a 2.5:3.5 TTS card with the supplied Special Move Types styling."""
    if height < 512:
        raise ValueError("card height must be at least 512 pixels")
    width = round(height * 180 / 252)
    image = Image.new("RGB", (width, height), PAGE)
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
    header_layer = Image.new("RGBA", (round(width * 0.58), round(height * 0.055)), (0, 0, 0, 0))
    ImageDraw.Draw(header_layer).text((0, 0), "SPECIAL MOVE TYPES", font=header_font, fill=(239, 241, 235, 255))
    header_bounds = header_layer.getbbox()
    header_glyphs = header_layer.crop(header_bounds)
    header_glyphs = header_glyphs.resize((round(header_glyphs.width * 0.89), header_glyphs.height), Image.Resampling.LANCZOS)
    image.paste(header_glyphs, (round(width * 0.018), round(height * 0.030) + header_bounds[1]), header_glyphs)
    draw = ImageDraw.Draw(image)

    left_x, left_right = round(width * 0.008), round(width * 0.824)
    rail_left, rail_right = round(width * 0.835), round(width * 0.992)
    margin = round(width * 0.020)
    intro_y = round(height * 0.128)
    intro_size = round(height * 0.0205)
    intro_regular, intro_bold = _font(REGULAR, intro_size), _font(BOLD, intro_size)
    for block in move.intro:
        intro_y = _draw_inline(draw, block, left_x, intro_y, left_right - left_x - margin,
                               intro_regular, intro_bold, (223, 223, 223), round(height * 0.044),
                               bullet=block.startswith("• "))

    title_strip = [
        (left_x, round(height * 0.258)),
        (round(width * 0.981), round(height * 0.258)),
        (round(width * 0.995), round(height * 0.285)),
        (round(width * 0.995), round(height * 0.347)),
        (left_x, round(height * 0.347)),
    ]
    draw.polygon(title_strip, fill=(218, 218, 218))
    title_size = round(height * 0.043)
    title_font = _font(TITLE, title_size)
    title = move.title.upper()
    max_title = left_right - margin * 2
    while draw.textlength(title, font=title_font) > max_title * 0.83 and title_size > round(height * 0.026):
        title_size -= 1
        title_font = _font(TITLE, title_size)
    layer = Image.new("RGBA", (max(2, round(max_title * 1.5)), round(height * 0.07)), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((0, 0), title, font=title_font, fill=(10, 10, 10, 255))
    bounds = layer.getbbox()
    glyph = layer.crop(bounds)
    title_width = round(glyph.width * 0.82)
    glyph = glyph.resize((title_width, glyph.height), Image.Resampling.LANCZOS)
    image.paste(glyph, (margin, round(height * 0.276) + bounds[1]), glyph)
    draw = ImageDraw.Draw(image)
    if move.number:
        number_font = _font(REGULAR, round(height * 0.025))
        number_x = margin + title_width + round(width * 0.012)
        if number_x + draw.textlength(move.number, font=number_font) <= left_right - margin:
            draw.text((number_x, round(height * 0.282)), move.number, font=number_font, fill=(20, 20, 20))

    body_top, body_bottom = round(height * 0.347), round(height * 0.992)
    draw.rectangle((left_x, body_top, left_right, body_bottom), fill=PANEL)
    _draw_rail(image, (rail_left, body_top, rail_right, body_bottom))
    draw = ImageDraw.Draw(image)
    draw.rectangle((left_right, body_top, rail_left - 1, body_bottom), fill=DIVIDER)

    body_size = round(height * 0.0235)
    regular, bold = _font(REGULAR, body_size), _font(BOLD, body_size)
    label_font = _font(BOLD, round(body_size * 1.08))
    line_height = round(height * 0.043)
    text_width = left_right - left_x - margin * 2 - round(width * 0.014)
    body_height = body_bottom - body_top
    weights = {
        "SET-UP DISTANCE": 0.072, "MAXIMUM DISTANCE": 0.072,
        "ELIGIBLE IF": 0.237, "EFFECT": 0.082,
        "WHILE MOVING": 0.124, "AFTER MOVING": 0.132,
        "WHEN": 0.12, "TARGET": 0.10,
    }
    row_weights = [weights.get(label, max(0.075, 0.038 * max(1, len(content)))) for label, content in move.sections]
    total_weight = sum(row_weights) or 1.0
    row_heights = [round(body_height * weight / total_weight) for weight in row_weights]
    if row_heights:
        row_heights[-1] = body_height - sum(row_heights[:-1])

    y = body_top
    for index, (label, content) in enumerate(move.sections):
        row_top, row_bottom = y, y + row_heights[index]
        top_pad = round(height * 0.016)
        if label in {"SET-UP DISTANCE", "MAXIMUM DISTANCE"}:
            draw.rectangle((left_x, row_top, left_right, row_bottom), fill=DISTANCE)
            value = " ".join(content).strip()
            _draw_inline(draw, f"**{label}:** {value}".strip(), left_x + margin,
                         row_top + (row_heights[index] - line_height) // 2,
                         text_width, regular, label_font, (239, 239, 239), line_height)
        elif label == "ELIGIBLE IF":
            text_y = row_top + top_pad
            draw.text((left_x + margin, text_y), "ELIGIBLE IF:", font=label_font, fill=LABEL_TEXT)
            text_y += line_height + round(height * 0.028)
            for block in content:
                bullet = block.startswith("• ")
                value = block[2:] if bullet else block
                text_y = _draw_inline(draw, value, left_x + margin, text_y, text_width,
                                      regular, bold, PANEL_TEXT, line_height, bullet=bullet)
                text_y += round(height * 0.009)
        else:
            text_y = row_top + top_pad
            for block_index, block in enumerate(content):
                value = (f"**{label}:** " if block_index == 0 else "") + block
                text_y = _draw_inline(draw, value, left_x + margin, text_y, text_width,
                                      regular, bold, PANEL_TEXT, line_height)
        if index < len(move.sections) - 1:
            draw.line((left_x, row_bottom, left_right, row_bottom), fill=DIVIDER,
                      width=max(1, round(height * 0.001)))
        y = row_bottom

    Path(output).parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)
    return Path(output)

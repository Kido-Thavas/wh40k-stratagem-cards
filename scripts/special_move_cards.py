"""Parse and render named rule panels and Wahapedia Special Move Types cards."""
from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class DivFragment:
    start: int
    end: int
    inner_html: str
    html: str
    classes: tuple[str, ...]


@dataclass(frozen=True)
class RulePanel:
    title: str
    number: str
    html: str
    blocks: tuple[str, ...]
    icon_class: str = ""


@dataclass(frozen=True)
class SpecialMove:
    title: str
    number: str
    intro: tuple[str, ...]
    sections: tuple[tuple[str, tuple[str, ...]], ...]
    icon_class: str = "str11AMove"


_DIV_TAG = re.compile(r"</?div\b[^>]*>", re.IGNORECASE | re.DOTALL)
_ATTR_CLASS = re.compile(r"\bclass\s*=\s*(['\"])(.*?)\1", re.IGNORECASE | re.DOTALL)
_LABELS = {
    "SET-UP DISTANCE", "MAXIMUM DISTANCE", "ELIGIBLE IF", "EFFECT",
    "WHILE MOVING", "AFTER MOVING", "WHEN", "TARGET",
}


def _class_tokens(tag: str) -> tuple[str, ...]:
    match = _ATTR_CLASS.search(tag)
    return tuple(match.group(2).split()) if match else ()


def extract_div_fragments(markup: str, class_name: str) -> list[DivFragment]:
    """Return complete nested divs carrying class_name, preserving original HTML."""
    stack: list[tuple[int, int, tuple[str, ...]]] = []
    found: list[DivFragment] = []
    for match in _DIV_TAG.finditer(markup):
        tag = match.group(0)
        if tag.startswith("</"):
            if not stack:
                continue
            start, inner_start, classes = stack.pop()
            if class_name in classes:
                found.append(DivFragment(
                    start=start,
                    end=match.end(),
                    inner_html=markup[inner_start:match.start()],
                    html=markup[start:match.end()],
                    classes=classes,
                ))
        else:
            stack.append((match.start(), match.end(), _class_tokens(tag)))
    found.sort(key=lambda item: item.start)
    return found


def html_to_blocks(markup: str, *, keep_examples: bool = True) -> list[str]:
    """Convert export HTML to readable text blocks while retaining bold emphasis."""
    text = markup or ""
    if not keep_examples:
        text = re.sub(r'<div class="redExample">.*?</div>', "", text, flags=re.DOTALL)

    def table_to_text(match: re.Match[str]) -> str:
        output = []
        for row in re.findall(r"<tr\b.*?>(.*?)</tr>", match.group(0), flags=re.DOTALL | re.IGNORECASE):
            cells = [re.sub(r"<[^>]+>", "", cell).strip() for cell in
                     re.findall(r"<t[dh]\b.*?>(.*?)</t[dh]>", row, flags=re.DOTALL | re.IGNORECASE)]
            cells = [html.unescape(cell) for cell in cells if cell]
            if not cells:
                continue
            output.append(("• **" + cells[0] + ":** " + " – ".join(cells[1:])) if len(cells) > 1 else "• " + cells[0])
        return "\n" + "\n".join(output) + "\n"

    text = re.sub(r"<table\b.*?</table>", table_to_text, text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(
        r'<span class="kwb[^\"]*">(.*?)</span>',
        lambda match: "**" + re.sub(r"<[^>]+>", "", match.group(1)).strip().upper() + "**",
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    text = re.sub(r"</?(?:b|strong)\b[^>]*>", "**", text, flags=re.IGNORECASE)
    text = re.sub(r"<li\b[^>]*>", "\n• ", text, flags=re.IGNORECASE)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</(?:ul|ol|div|p|tr|h[1-6])\s*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace("\xa0", " ")
    text = re.sub(r"\*\*\s*\*\*", " ", text)
    blocks = []
    for line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", line).strip()
        if line:
            blocks.append(line)
    return blocks


def _plain(markup: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", markup)).strip()


def _panel_from_wrapper(fragment: DivFragment) -> RulePanel:
    headings = extract_div_fragments(fragment.html, "str11HeadBlock")
    if not headings:
        raise ValueError("rule panel is missing its str11HeadBlock title")
    head = headings[0].inner_html
    number_match = re.search(r'<span\b[^>]*class=["\']h_number["\'][^>]*>(.*?)</span>', head, flags=re.DOTALL | re.IGNORECASE)
    number = _plain(number_match.group(1)) if number_match else ""
    title_html = re.sub(r'<span\b[^>]*class=["\']h_number["\'][^>]*>.*?</span>', "", head, flags=re.DOTALL | re.IGNORECASE)
    title = re.sub(r"\s+", " ", _plain(title_html)).strip()

    text_divs = extract_div_fragments(fragment.html, "str11Text")
    body_html = text_divs[0].inner_html if text_divs else fragment.html
    icon_match = re.search(r'class=["\'][^"\']*\b(str11A[A-Za-z0-9_-]+)', fragment.html)
    icon_class = icon_match.group(1) if icon_match else ""
    return RulePanel(title=title, number=number, html=body_html,
                     blocks=tuple(html_to_blocks(body_html)), icon_class=icon_class)


def extract_rule_panels(description: str) -> tuple[str, list[RulePanel]]:
    """Split a rule description into its lead-in HTML and named str11Wrap panels."""
    wrappers = extract_div_fragments(description or "", "str11Wrap")
    if not wrappers:
        return description or "", []
    intro = (description or "")[:wrappers[0].start]
    return intro, [_panel_from_wrapper(wrapper) for wrapper in wrappers]


def _split_labeled_sections(blocks: Iterable[str]) -> tuple[tuple[str, tuple[str, ...]], ...]:
    sections: list[tuple[str, list[str]]] = []
    current: list[str] | None = None
    for block in blocks:
        plain = block.replace("**", "").strip()
        match = re.match(r"^([A-Z][A-Z /-]+):(?:\s*(.*))?$", plain)
        label = match.group(1).strip() if match else ""
        if label in _LABELS:
            current = []
            sections.append((label, current))
            remainder = (match.group(2) or "").strip()
            if remainder:
                current.append(remainder)
        elif current is not None:
            current.append(block)
        elif block:
            current = [block]
            sections.append(("DETAILS", current))
    return tuple((label, tuple(items)) for label, items in sections)


def parse_special_move_types(description: str) -> tuple[tuple[str, ...], list[SpecialMove]]:
    """Extract Special Move Types intro and each individually named move block."""
    intro_html, panels = extract_rule_panels(description)
    intro = tuple(html_to_blocks(intro_html))
    moves = [SpecialMove(
        title=panel.title,
        number=panel.number,
        intro=intro,
        sections=_split_labeled_sections(panel.blocks),
        icon_class=panel.icon_class or "str11AMove",
    ) for panel in panels]
    return intro, moves


_FONT_REGULAR = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
)
_FONT_BOLD = (
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)
_FONT_BLACK = (
    "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)


def _font(candidates: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont:
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    raise OSError(f"could not load any font candidate: {candidates}")


def _wrap(text: str, regular: ImageFont.FreeTypeFont, bold: ImageFont.FreeTypeFont,
          max_width: int, draw: ImageDraw.ImageDraw) -> list[list[tuple[str, bool]]]:
    parts = re.split(r"(\*\*)", text)
    tokens: list[tuple[str, bool]] = []
    is_bold = False
    for part in parts:
        if part == "**":
            is_bold = not is_bold
        elif part:
            tokens.extend((word, is_bold) for word in re.findall(r"\S+|\s+", part))
    lines: list[list[tuple[str, bool]]] = [[]]
    width = 0
    for token, is_token_bold in tokens:
        token_width = draw.textlength(token, font=bold if is_token_bold else regular)
        if token.isspace():
            if lines[-1]:
                lines[-1].append((token, is_token_bold))
                width += token_width
            continue
        if width + token_width > max_width and lines[-1]:
            lines.append([])
            width = 0
        lines[-1].append((token, is_token_bold))
        width += token_width
    return lines


def _draw_markup(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, max_width: int,
                 regular: ImageFont.FreeTypeFont, bold: ImageFont.FreeTypeFont,
                 color: tuple[int, int, int], line_height: int,
                 bullet: bool = False) -> int:
    effective_width = max_width - (line_height // 2 if bullet else 0)
    lines = _wrap(text, regular, bold, effective_width, draw)
    for line_index, line in enumerate(lines):
        cursor_x = x
        if bullet and line_index == 0:
            draw.rectangle((x, y + line_height // 3, x + max(5, line_height // 8), y + line_height // 3 + max(5, line_height // 8)), fill=color)
            cursor_x += line_height // 2
        for token, is_bold in line:
            selected = bold if is_bold else regular
            draw.text((cursor_x, y), token, font=selected, fill=color)
            cursor_x += draw.textlength(token, font=selected)
        y += line_height
    return y


def _draw_move_icon(draw: ImageDraw.ImageDraw, panel_box: tuple[int, int, int, int], icon_class: str) -> None:
    x0, y0, x1, y1 = panel_box
    cx = (x0 + x1) // 2
    cy = y0 + int((y1 - y0) * 0.20)
    radius = int((x1 - x0) * 0.28)
    white = (245, 244, 231)
    if "Move" in icon_class or not icon_class:
        points = [
            (cx, cy - radius), (cx + radius, cy - radius // 4),
            (cx + radius // 2, cy - radius // 4),
            (cx + radius // 2, cy + radius // 2),
            (cx - radius // 2, cy + radius // 2),
            (cx - radius // 2, cy - radius // 4),
            (cx - radius, cy - radius // 4),
        ]
        draw.polygon(points, fill=white)
        circle_r = max(8, radius // 3)
        circle_y = cy + int(radius * 0.95)
        draw.ellipse((cx - circle_r, circle_y - circle_r, cx + circle_r, circle_y + circle_r), fill=white)
    elif "Shoot" in icon_class:
        draw.ellipse((cx - radius // 2, cy - radius // 2, cx + radius // 2, cy + radius // 2), outline=white, width=max(4, radius // 10))
        draw.line((cx - radius, cy, cx + radius, cy), fill=white, width=max(4, radius // 10))
        draw.line((cx, cy - radius, cx, cy + radius), fill=white, width=max(4, radius // 10))
    else:
        draw.polygon([(cx, cy - radius), (cx + radius // 2, cy), (cx, cy + radius), (cx - radius // 2, cy)], outline=white, fill=None)
        draw.line((cx - radius // 2, cy + radius, cx + radius // 2, cy - radius), fill=white, width=max(4, radius // 8))


def _draw_pattern(image: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    panel = Image.new("RGB", (x1 - x0, y1 - y0), (62, 37, 44))
    pattern = ImageDraw.Draw(panel)
    panel_width, panel_height = panel.size
    step = max(26, panel_width // 5)
    for offset in range(-panel_height, panel_width + panel_height, step):
        pattern.line((offset, 0, offset - panel_height, panel_height), fill=(82, 48, 56), width=max(2, step // 20))
        pattern.line((offset, 0, offset + panel_height, panel_height), fill=(45, 31, 36), width=max(2, step // 24))
    for row in range(0, panel_height, step * 2):
        for col in range(0, panel_width, step * 2):
            pattern.polygon([(col, row), (col + step, row + step), (col, row + step * 2), (col - step, row + step)], outline=(105, 65, 71), width=max(1, step // 28))
    image.paste(panel, (x0, y0))


def render_special_move_card(move: SpecialMove, output: str | Path, *, height: int = 4096) -> Path:
    """Render one move as a card following the supplied SPECIAL MOVE TYPES reference."""
    if height < 512:
        raise ValueError("card height must be at least 512 pixels")
    width = round(height * 180 / 252)
    image = Image.new("RGB", (width, height), (223, 223, 222))
    draw = ImageDraw.Draw(image)

    header_h = int(height * 0.10)
    intro_top = int(height * 0.12)
    title_top = int(height * 0.275)
    body_top = int(height * 0.355)
    right_x = int(width * 0.835)
    left_x = int(width * 0.008)
    left_right = int(width * 0.827)
    margin_x = int(width * 0.026)

    draw.rectangle((0, 0, width, header_h), fill=(77, 98, 96))
    header_font = _font(_FONT_BOLD, int(height * 0.034))
    draw.text((margin_x, int(height * 0.025)), "SPECIAL MOVE TYPES", font=header_font, fill=(245, 245, 240))

    intro_font_size = int(height * 0.028)
    regular = _font(_FONT_REGULAR, intro_font_size)
    bold = _font(_FONT_BOLD, intro_font_size)
    intro_y = intro_top
    intro_line_height = int(height * 0.036)
    for block in move.intro:
        intro_y = _draw_markup(draw, block, margin_x, intro_y, left_right - margin_x * 2,
                               regular, bold, (42, 42, 42), intro_line_height,
                               bullet=block.startswith("• "))

    title_bottom = body_top - int(height * 0.012)
    draw.rectangle((0, title_top, left_right, title_bottom), fill=(224, 224, 222))
    title_font_size = int(height * 0.038)
    title_font = _font(_FONT_BLACK, title_font_size)
    max_title_width = left_right - margin_x * 2
    title_text = move.title.upper()
    while draw.textlength(title_text, font=title_font) > max_title_width * 0.79 and title_font_size > int(height * 0.022):
        title_font_size -= 2
        title_font = _font(_FONT_BLACK, title_font_size)
    draw.text((margin_x, title_top + int(height * 0.018)), title_text, font=title_font, fill=(18, 18, 18))
    if move.number:
        number_font = _font(_FONT_REGULAR, int(height * 0.020))
        number_x = min(left_right - margin_x, margin_x + draw.textlength(title_text, font=title_font) + int(height * 0.012))
        draw.text((number_x, title_top + int(height * 0.027)), move.number, font=number_font, fill=(28, 28, 28))

    icon_box = (right_x, body_top, width - int(width * 0.01), height - int(height * 0.012))
    _draw_pattern(image, icon_box)
    draw = ImageDraw.Draw(image)
    _draw_move_icon(draw, icon_box, move.icon_class)

    body_font_base = int(height * 0.026)
    rendered = False
    for scale in (1.0, 0.92, 0.84, 0.76, 0.68):
        body_font_size = max(12, int(body_font_base * scale))
        body_regular = _font(_FONT_REGULAR, body_font_size)
        body_bold = _font(_FONT_BOLD, body_font_size)
        label_font = _font(_FONT_BOLD, int(body_font_size * 1.08))
        line_height = int(body_font_size * 1.32)
        y = body_top
        for label, content in move.sections:
            if label in {"SET-UP DISTANCE", "MAXIMUM DISTANCE"}:
                text_content = " ".join(content).strip()
                bar_h = max(int(height * 0.060), line_height + int(height * 0.014))
                y += bar_h
            else:
                y += int(height * 0.012)
                y += line_height + int(height * 0.006)
                for block in content:
                    is_bullet = block.startswith("• ")
                    text_value = block[2:] if is_bullet else block
                    lines = _wrap(text_value, body_regular, body_bold,
                                  left_right - margin_x * 2 - (line_height // 2 if is_bullet else 0), draw)
                    y += max(1, len(lines)) * line_height + int(height * 0.004)
                y += int(height * 0.018)
        if y <= height - int(height * 0.028):
            rendered = True
            break
    if not rendered:
        raise ValueError(f"special move '{move.title}' does not fit on one card at height {height}")

    y = body_top
    left_box = (left_x, body_top, left_right, height - int(height * 0.012))
    draw.rectangle(left_box, fill=(39, 39, 39))
    for label, content in move.sections:
        if label in {"SET-UP DISTANCE", "MAXIMUM DISTANCE"}:
            text_content = " ".join(content).strip()
            bar_h = max(int(height * 0.060), line_height + int(height * 0.014))
            draw.rectangle((left_x, y, left_right, y + bar_h), fill=(94, 116, 126))
            draw.text((left_x + margin_x, y + int((bar_h - line_height) / 2)),
                      f"{label}: {text_content}".strip(), font=label_font, fill=(244, 244, 240))
            y += bar_h
        else:
            y += int(height * 0.012)
            draw.text((left_x + margin_x, y), f"{label}:", font=label_font, fill=(240, 240, 235))
            y += line_height + int(height * 0.006)
            for block in content:
                is_bullet = block.startswith("• ")
                text_value = block[2:] if is_bullet else block
                y = _draw_markup(draw, text_value, left_x + margin_x, y,
                                 left_right - margin_x * 2, body_regular, body_bold,
                                 (230, 230, 225), line_height, bullet=is_bullet)
                y += int(height * 0.004)
            y += int(height * 0.016)
            draw.line((left_x, y, left_right, y), fill=(205, 205, 200), width=max(1, int(height * 0.001)))
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)
    return Path(output)

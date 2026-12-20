"""Shared full-title rendering for source cards and final TTS sheets."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont


def title_lines(title, font, max_width):
    """Wrap a title at word boundaries without dropping any of its text."""
    lines, current = [], ""
    for word in title.split():
        candidate = f"{current} {word}".strip()
        if current and font.getlength(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def restore_title(image: Image.Image, title: str) -> Image.Image:
    """Replace an ellipsized source title with its complete data-backed name."""
    scale = image.width / 180.0
    css_to_points = 0.75
    bar_width = round(200 * css_to_points * scale)
    bar_height = round(36 * css_to_points * image.height / 252.0)
    title_text_width = round(178 * css_to_points * scale)
    content_height = round(27 * css_to_points * image.height / 252.0)
    draw = ImageDraw.Draw(image)
    draw.polygon(
        [(0, 0), (bar_width - round(12 * css_to_points * scale), 0),
         (bar_width, round(10 * css_to_points * image.height / 252.0)),
         (bar_width, bar_height), (0, bar_height)],
        fill="#050505",
    )

    font_size = round(14 * css_to_points * scale)
    min_size = max(1, round(8 * css_to_points * scale))
    while True:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
        lines = title_lines(title, font, title_text_width)
        if (
            len(lines) <= 2
            and font_size * len(lines) <= content_height
            and all(font.getlength(line) <= title_text_width for line in lines)
        ):
            break
        if font_size <= min_size:
            break
        font_size -= 1

    line_height = font_size
    text_y = max(0, (bar_height - line_height * len(lines)) // 2)
    for line in lines:
        draw.text(
            (round(8 * css_to_points * scale), text_y),
            line, fill="#dcecd2", font=font,
        )
        text_y += line_height
    return image

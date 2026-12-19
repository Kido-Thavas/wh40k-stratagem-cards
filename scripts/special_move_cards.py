"""Parse named Wahapedia rule panels and landscape Special Move Types cards."""
from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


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
                    start=start, end=match.end(),
                    inner_html=markup[inner_start:match.start()],
                    html=markup[start:match.end()], classes=classes,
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
            if cells:
                output.append(("• **" + cells[0] + ":** " + " – ".join(cells[1:])) if len(cells) > 1 else "• " + cells[0])
        return "\n" + "\n".join(output) + "\n"

    text = re.sub(r"<table\b.*?</table>", table_to_text, text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(
        r'<span class="kwb[^\"]*">(.*?)</span>',
        lambda m: "**" + re.sub(r"<[^>]+>", "", m.group(1)).strip().upper() + "**",
        text, flags=re.DOTALL | re.IGNORECASE,
    )
    text = re.sub(r"</?(?:b|strong)\b[^>]*>", "**", text, flags=re.IGNORECASE)
    text = re.sub(r"<li\b[^>]*>", "\n• ", text, flags=re.IGNORECASE)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</(?:ul|ol|div|p|tr|h[1-6])\s*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace("\xa0", " ")
    text = re.sub(r"\*\*\s*\*\*", " ", text)
    return [line for raw in text.splitlines()
            if (line := re.sub(r"[ \t]+", " ", raw).strip())]


def _plain(markup: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", markup)).strip()


def _highlight_html(markup: str) -> str:
    """Mark linked rules terms for the violet emphasis in the reference."""
    def highlight_span(match: re.Match[str]) -> str:
        return "[[" + match.group(1) + "]]"

    markup = re.sub(
        r'<span\b[^>]*class=["\'][^"\']*\b(?:kwb|kwn)[^"\']*["\'][^>]*>(.*?)</span>',
        highlight_span, markup, flags=re.DOTALL | re.IGNORECASE,
    )

    def highlight_link(match: re.Match[str]) -> str:
        inner = match.group(2).replace("[[", "").replace("]]", "")
        return "[[" + inner + "]]"

    return re.sub(
        r'(<a\b[^>]*>)(.*?)(</a>)',
        lambda match: highlight_link(match),
        markup, flags=re.DOTALL | re.IGNORECASE,
    )


def _panel_from_wrapper(fragment: DivFragment, *, accent_links: bool = False) -> RulePanel:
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
    block_html = _highlight_html(body_html) if accent_links else body_html
    return RulePanel(title, number, body_html, tuple(html_to_blocks(block_html)), icon_class)


def extract_rule_panels(description: str, *, accent_links: bool = False) -> tuple[str, list[RulePanel]]:
    """Split a description into its lead-in HTML and named str11Wrap panels."""
    wrappers = extract_div_fragments(description or "", "str11Wrap")
    if not wrappers:
        return description or "", []
    intro = (description or "")[:wrappers[0].start]
    return intro, [_panel_from_wrapper(part, accent_links=accent_links) for part in wrappers]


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
    """Extract the intro and each individually named special move."""
    intro_html, panels = extract_rule_panels(description, accent_links=True)
    intro = tuple(html_to_blocks(_highlight_html(intro_html)))
    moves = [SpecialMove(
        title=panel.title, number=panel.number, intro=intro,
        sections=_split_labeled_sections(panel.blocks),
        icon_class=panel.icon_class or "str11AMove",
    ) for panel in panels]
    return intro, moves


def render_special_move_card(move: SpecialMove, output: str | Path, *, height: int = 4096) -> Path:
    """Render one landscape TTS card using the dedicated reference-matched style."""
    try:
        from .special_move_style import render_special_move_card as render
    except ImportError:
        from special_move_style import render_special_move_card as render
    return render(move, output, height=height)

"""Helpers for indexing the actual files returned by the rule-card renderer."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable


def index_rendered_files(
    card_root: str | Path,
    rendered_files: Iterable[str | Path],
    *,
    kind: str,
    title: str,
    context: str,
) -> list[dict[str, str]]:
    """Create one index record per rendered output, including split-card pages."""
    root = Path(card_root)
    paths = [Path(path) for path in rendered_files]
    entries = []
    for index, path in enumerate(paths, start=1):
        indexed_title = title
        if len(paths) > 1:
            indexed_title = f"{title} (Part {index}/{len(paths)})"
        entries.append({
            "file": path.relative_to(root).as_posix(),
            "kind": kind,
            "title": indexed_title,
            "context": context,
        })
    return entries

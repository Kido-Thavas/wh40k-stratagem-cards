"""Reader for Wahapedia's pipe-delimited export, including unquoted multiline HTML fields."""
from __future__ import annotations

import csv
import re
from pathlib import Path

_RECORD_START = re.compile(r"^\d{9}\|")
_NEWLINE_TOKEN = "\ufdd0WAHAPEDIA_NEWLINE\ufdd1"


def read_pipe_csv_text(text: str, *, source: str = "<memory>") -> list[dict[str, str]]:
    """Parse a pipe-delimited Wahapedia table without splitting multiline HTML cells.

    The export specification identifies descriptions as HTML. Some exports place
    literal line breaks inside those unquoted cells, so csv.DictReader sees them as
    separate records. We group physical lines by the nine-digit record ID first,
    then let csv.reader split the completed logical record on the pipe delimiter.
    """
    physical_lines = text.lstrip("\ufeff").splitlines()
    if not physical_lines:
        return []

    headers = next(csv.reader([physical_lines[0]], delimiter="|"))
    if headers and headers[-1] == "":
        headers.pop()

    logical_records: list[str] = []
    current: list[str] = []
    for line_number, line in enumerate(physical_lines[1:], start=2):
        if _RECORD_START.match(line):
            if current:
                logical_records.append(_NEWLINE_TOKEN.join(current))
            current = [line]
        elif current:
            current.append(line)
        elif line.strip():
            raise ValueError(
                f"{source}:{line_number}: content appears before the first data record"
            )

    if current:
        logical_records.append(_NEWLINE_TOKEN.join(current))

    rows: list[dict[str, str]] = []
    for index, logical in enumerate(logical_records, start=1):
        fields = next(csv.reader([logical], delimiter="|", strict=True))
        if fields and fields[-1] == "" and len(fields) == len(headers) + 1:
            fields.pop()
        if len(fields) != len(headers):
            record_id = fields[0] if fields else f"record {index}"
            raise ValueError(
                f"{source}: {record_id}: expected {len(headers)} fields, got {len(fields)}"
            )
        fields = [value.replace(_NEWLINE_TOKEN, "\n") for value in fields]
        rows.append(dict(zip(headers, fields)))
    return rows


def read_pipe_csv(path: str | Path) -> list[dict[str, str]]:
    path = Path(path)
    return read_pipe_csv_text(path.read_text(encoding="utf-8-sig"), source=str(path))

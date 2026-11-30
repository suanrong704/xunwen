from __future__ import annotations

import csv
import re
from pathlib import Path

from backend.services.parsed import ParseError, ParsedBuilder


def parse_csv(path: Path):
    builder = ParsedBuilder()
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    builder.table(rows, 1, "")
    if not builder.blocks:
        raise ParseError("empty_text", "文档没有可索引文本。")
    return builder.finish(1, [])


def parse_txt(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    builder = ParsedBuilder()
    builder.text(text, 1, "")
    if not builder.blocks:
        raise ParseError("empty_text", "文档没有可索引文本。")
    return builder.finish(1, [])


def parse_markdown(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    builder = ParsedBuilder()
    section = ""
    table_lines: list[str] = []

    def flush_table() -> None:
        nonlocal table_lines
        if table_lines:
            rows = [
                [cell.strip() for cell in line.strip().strip("|").split("|")]
                for line in table_lines
                if not re.match(r"^\s*\|?\s*:?-+", line)
            ]
            builder.table(rows, 1, section)
            table_lines = []

    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            table_lines.append(line)
            continue
        flush_table()
        match = re.match(r"^(#{1,6})\s+(.*)$", line)
        if match:
            section = builder.heading(match.group(2), 1)
        elif line.strip():
            builder.text(line, 1, section)
    flush_table()
    if not builder.blocks:
        raise ParseError("empty_text", "文档没有可索引文本。")
    return builder.finish(1, [])

from __future__ import annotations

from pathlib import Path
from statistics import median

import pdfplumber

from backend.config import PDF_HEADING_SCALE, PDF_MIN_TEXT_CHARS_PER_DOC
from backend.services.parsed import ParseError, ParsedBuilder


def _valid_table(table) -> list[list[str]] | None:
    rows = table.extract()
    if rows is None or len(rows) < 2:
        return None
    width = len(rows[0]) if rows[0] else 0
    if width < 2 or any(len(row) != width for row in rows):
        return None
    if any(cell is None for row in rows for cell in row):
        return None
    if sum(bool(str(cell).strip()) for cell in rows[0]) < 2:
        return None
    return rows


def _inside_table(line: dict, bbox: tuple[float, float, float, float]) -> bool:
    x0, top, x1, bottom = bbox
    return not (
        line["x1"] <= x0
        or line["x0"] >= x1
        or line["bottom"] <= top
        or line["top"] >= bottom
    )


def parse_pdf(path: Path):
    builder = ParsedBuilder()
    warnings: list[str] = []
    total_text = 0
    table_fallback = False
    with pdfplumber.open(path) as pdf:
        page_count = len(pdf.pages)
        for page_index, page in enumerate(pdf.pages, start=1):
            chars = page.chars
            sizes = [float(char.get("size", 0)) for char in chars]
            body_size = median(sizes) if sizes else 0
            current_section = ""
            lines = page.extract_text_lines(return_chars=True)
            contents: list[tuple[float, str, dict]] = []
            valid_tables: list[tuple[float, float, float, float]] = []
            for table in page.find_tables():
                rows = _valid_table(table)
                if rows is None:
                    table_fallback = True
                    continue
                valid_tables.append(tuple(table.bbox))
                contents.append(
                    (
                        float(table.bbox[1]),
                        "table",
                        {"rows": rows},
                    )
                )
            for line in lines:
                if any(_inside_table(line, bbox) for bbox in valid_tables):
                    continue
                contents.append((float(line["top"]), "line", line))

            for _, kind, content in sorted(contents, key=lambda item: item[0]):
                if kind == "table":
                    builder.table(
                        content["rows"],
                        page_index,
                        current_section,
                    )
                    continue
                text = (content.get("text") or "").strip()
                if not text:
                    continue
                total_text += len(text)
                line_chars = content.get("chars") or []
                line_sizes = [
                    float(char.get("size", 0)) for char in line_chars
                ]
                fonts = " ".join(
                    str(char.get("fontname", "")) for char in line_chars
                )
                line_size = max(line_sizes) if line_sizes else body_size
                is_heading = (
                    body_size > 0
                    and (
                        line_size >= body_size * PDF_HEADING_SCALE
                        or "Bold" in fonts
                        or "Black" in fonts
                        or "Heavy" in fonts
                    )
                )
                if len(text) <= 80 and is_heading:
                    current_section = builder.heading(text, page_index)
                else:
                    builder.text(text, page_index, current_section)

    if total_text < PDF_MIN_TEXT_CHARS_PER_DOC:
        raise ParseError(
            "ocr_required",
            "可能是扫描件，需 OCR（本期不支持）",
        )
    if table_fallback:
        warnings.append("table_fallback")
    return builder.finish(page_count, warnings)

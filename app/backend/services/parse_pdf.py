from __future__ import annotations

from pathlib import Path
from statistics import median

import pdfplumber

from backend.config import PDF_HEADING_SCALE, PDF_MIN_TEXT_CHARS_PER_DOC
from backend.services.parsed import ParseError, ParsedBuilder


def parse_pdf(path: Path):
    builder = ParsedBuilder()
    warnings: list[str] = []
    total_text = 0
    with pdfplumber.open(path) as pdf:
        page_count = len(pdf.pages)
        for page_index, page in enumerate(pdf.pages, start=1):
            chars = page.chars
            sizes = [float(char.get("size", 0)) for char in chars]
            body_size = median(sizes) if sizes else 0
            current_section = ""
            lines = page.extract_text_lines(return_chars=True)
            for line in lines:
                text = (line.get("text") or "").strip()
                if not text:
                    continue
                total_text += len(text)
                line_chars = line.get("chars") or []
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
            tables = page.extract_tables()
            if tables:
                for table in tables:
                    builder.table(table, page_index, current_section or "")
            elif any(
                "table" in str(char.get("object_type", "")).casefold()
                for char in []
            ):
                warnings.append("table_fallback")

    if total_text < PDF_MIN_TEXT_CHARS_PER_DOC:
        raise ParseError(
            "ocr_required",
            "可能是扫描件，需 OCR（本期不支持）",
        )
    return builder.finish(page_count, warnings)

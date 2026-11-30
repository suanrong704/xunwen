from __future__ import annotations

from pathlib import Path

import docx
import openpyxl
import pptx
from docx.table import Table
from docx.text.paragraph import Paragraph

from backend.services.parsed import ParseError, ParsedBuilder


def parse_docx(path: Path):
    document = docx.Document(path)
    builder = ParsedBuilder()
    section = ""
    body = document.element.body
    for child in body.iterchildren():
        if child.tag.endswith("}p"):
            paragraph = Paragraph(child, document)
            text = paragraph.text.strip()
            if not text:
                continue
            if paragraph.style.name.startswith("Heading") or paragraph.style.name == "Title":
                section = builder.heading(text, 1)
            else:
                builder.text(text, 1, section)
        elif child.tag.endswith("}tbl"):
            table = Table(child, document)
            rows = [[cell.text for cell in row.cells] for row in table.rows]
            builder.table(rows, 1, section)
    if not builder.blocks:
        raise ParseError("empty_text", "文档没有可索引文本。")
    return builder.finish(1, [])


def parse_xlsx(path: Path):
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    builder = ParsedBuilder()
    try:
        for sheet in workbook.worksheets:
            rows = [
                ["" if value is None else str(value) for value in row]
                for row in sheet.iter_rows(values_only=True)
                if any(value is not None and str(value).strip() for value in row)
            ]
            if rows:
                builder.table(rows, 1, sheet.title)
    finally:
        workbook.close()
    if not builder.blocks:
        raise ParseError("empty_text", "文档没有可索引文本。")
    return builder.finish(1, [])


def parse_pptx(path: Path):
    presentation = pptx.Presentation(path)
    builder = ParsedBuilder()
    for page_no, slide in enumerate(presentation.slides, start=1):
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                builder.text(shape.text, page_no, "")
    if not builder.blocks:
        raise ParseError("empty_text", "文档没有可索引文本。")
    return builder.finish(len(presentation.slides), [])

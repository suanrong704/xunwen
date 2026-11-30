from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Block:
    kind: str
    page_no: int
    section: str
    char_start: int
    char_end: int
    text: str


@dataclass
class ParsedDocument:
    page_count: int
    markdown: str
    blocks: list[Block] = field(default_factory=list)
    sections: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class ParseError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


class ParsedBuilder:
    def __init__(self):
        self.parts: list[str] = []
        self.offset = 0
        self.blocks: list[Block] = []
        self.sections: list[str] = []

    def add(
        self,
        kind: str,
        text: str,
        page_no: int,
        section: str,
        markdown_text: str | None = None,
    ) -> None:
        rendered = markdown_text if markdown_text is not None else text
        start = self.offset
        self.parts.append(rendered)
        self.offset += len(rendered)
        end = self.offset
        self.blocks.append(
            Block(
                kind=kind,
                page_no=page_no,
                section=section,
                char_start=start,
                char_end=end,
                text=rendered,
            )
        )
        self.parts.append("\n\n")
        self.offset += 2

    def heading(self, text: str, page_no: int) -> str:
        section = text.strip()
        if section and section not in self.sections:
            self.sections.append(section)
        self.add("heading", section, page_no, section, f"## {section}")
        return section

    def text(self, text: str, page_no: int, section: str) -> None:
        cleaned = text.strip()
        if cleaned:
            self.add("text", cleaned, page_no, section)

    def table(self, rows: list[list[str]], page_no: int, section: str) -> None:
        cleaned_rows = [
            [str(cell or "").replace("\n", " ").strip() for cell in row]
            for row in rows
            if row and any(str(cell or "").strip() for cell in row)
        ]
        if not cleaned_rows:
            return
        width = max(len(row) for row in cleaned_rows)
        normalized = [row + [""] * (width - len(row)) for row in cleaned_rows]
        header = normalized[0]
        markdown = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join("---" for _ in header) + " |",
        ]
        markdown.extend(
            "| " + " | ".join(row) + " |" for row in normalized[1:]
        )
        rendered = "\n".join(markdown)
        self.add("table", rendered, page_no, section)

    def finish(self, page_count: int, warnings: list[str]) -> ParsedDocument:
        return ParsedDocument(
            page_count=page_count,
            markdown="".join(self.parts).rstrip() + "\n",
            blocks=self.blocks,
            sections=self.sections,
            warnings=warnings,
        )


def write_parsed(parsed: ParsedDocument, output_dir: Path, doc_id: str) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    markdown_path = output_dir / f"{doc_id}.md"
    meta_path = output_dir / f"{doc_id}.meta.json"
    markdown_tmp = output_dir / f".{doc_id}.md.tmp"
    meta_tmp = output_dir / f".{doc_id}.meta.json.tmp"

    with markdown_tmp.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(parsed.markdown)
        stream.flush()
    meta = {
        "page_count": parsed.page_count,
        "blocks": [asdict(block) for block in parsed.blocks],
        "sections": parsed.sections,
        "warnings": parsed.warnings,
    }
    with meta_tmp.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(meta, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
    markdown_tmp.replace(markdown_path)
    meta_tmp.replace(meta_path)


def read_parsed(output_dir: Path, doc_id: str) -> ParsedDocument:
    output_dir = Path(output_dir)
    markdown = (output_dir / f"{doc_id}.md").read_text(encoding="utf-8")
    meta = json.loads(
        (output_dir / f"{doc_id}.meta.json").read_text(encoding="utf-8")
    )
    return ParsedDocument(
        page_count=int(meta["page_count"]),
        markdown=markdown,
        blocks=[Block(**block) for block in meta["blocks"]],
        sections=list(meta.get("sections", [])),
        warnings=list(meta.get("warnings", [])),
    )

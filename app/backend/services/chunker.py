from __future__ import annotations

from dataclasses import dataclass

import jieba

from backend.config import (
    CHUNK_MAX_CHARS,
    CHUNK_MIN_CHARS,
    CHUNK_OVERLAP_CHARS,
    TABLE_CHUNK_MAX_CHARS,
)
from backend.services.parsed import Block, ParsedDocument

_SENTENCE_BREAKS = frozenset("。！？\n")


@dataclass(frozen=True)
class ChunkDraft:
    text: str
    page_no: int
    section: str
    char_start: int
    char_end: int
    tokens: int
    short_chunk: bool


@dataclass(frozen=True)
class _Segment:
    char_start: int
    char_end: int
    text: str


def _split_long_span(span: _Segment) -> list[_Segment]:
    if len(span.text) <= CHUNK_MAX_CHARS:
        return [span]
    parts: list[_Segment] = []
    cursor = 0
    while cursor < len(span.text):
        end = min(cursor + CHUNK_MAX_CHARS, len(span.text))
        parts.append(
            _Segment(
                char_start=span.char_start + cursor,
                char_end=span.char_start + end,
                text=span.text[cursor:end],
            )
        )
        cursor = end
    return parts


def _text_segments(block: Block) -> list[_Segment]:
    segments: list[_Segment] = []
    start = 0
    for index, char in enumerate(block.text):
        if char not in _SENTENCE_BREAKS:
            continue
        end = index + 1
        text = block.text[start:end]
        if text:
            segments.extend(
                _split_long_span(
                    _Segment(
                        char_start=block.char_start + start,
                        char_end=block.char_start + end,
                        text=text,
                    )
                )
            )
        start = end
    if start < len(block.text):
        segments.extend(
            _split_long_span(
                _Segment(
                    char_start=block.char_start + start,
                    char_end=block.char_end,
                    text=block.text[start:],
                )
            )
        )
    return segments


def _draft(
    parsed: ParsedDocument,
    start: int,
    end: int,
    page_no: int,
    section: str,
) -> ChunkDraft:
    text = parsed.markdown[start:end]
    return ChunkDraft(
        text=text,
        page_no=page_no,
        section=section,
        char_start=start,
        char_end=end,
        tokens=len(jieba.lcut_for_search(text)),
        short_chunk=len(text) < CHUNK_MIN_CHARS,
    )


def _overlap_start(
    segments: list[_Segment],
    first: int,
    end: int,
) -> int:
    if end >= len(segments):
        return end
    next_size = segments[end].char_end - segments[end].char_start
    available = max(0, CHUNK_MAX_CHARS - next_size)
    boundary = segments[end - 1].char_end
    result = end
    for index in range(end - 1, first - 1, -1):
        overlap_size = boundary - segments[index].char_start
        if overlap_size > CHUNK_OVERLAP_CHARS or overlap_size > available:
            break
        result = index
    return result


def _text_chunks(
    parsed: ParsedDocument,
    segments: list[_Segment],
    page_no: int,
    section: str,
) -> list[ChunkDraft]:
    chunks: list[ChunkDraft] = []
    cursor = 0
    prefix = 0
    while cursor < len(segments):
        start = segments[prefix].char_start
        end_index = cursor
        while end_index < len(segments):
            candidate_end = segments[end_index].char_end
            if end_index > cursor and candidate_end - start > CHUNK_MAX_CHARS:
                break
            end_index += 1
        if end_index == cursor:
            end_index += 1
        chunks.append(
            _draft(
                parsed,
                start,
                segments[end_index - 1].char_end,
                page_no,
                section,
            )
        )
        prefix = _overlap_start(segments, prefix, end_index)
        cursor = end_index
    return chunks


def _table_chunks(
    parsed: ParsedDocument,
    block: Block,
) -> list[ChunkDraft]:
    if len(block.text) <= TABLE_CHUNK_MAX_CHARS:
        return [
            _draft(
                parsed,
                block.char_start,
                block.char_end,
                block.page_no,
                block.section,
            )
        ]
    chunks: list[ChunkDraft] = []
    group_start = block.char_start
    group_end = group_start
    offset = block.char_start
    for line in block.text.splitlines(keepends=True):
        line_end = offset + len(line)
        if (
            group_end > group_start
            and line_end - group_start > TABLE_CHUNK_MAX_CHARS
        ):
            chunks.append(
                _draft(
                    parsed,
                    group_start,
                    group_end,
                    block.page_no,
                    block.section,
                )
            )
            group_start = offset
        group_end = line_end
        offset = line_end
    if group_end > group_start:
        chunks.append(
            _draft(
                parsed,
                group_start,
                group_end,
                block.page_no,
                block.section,
            )
        )
    return chunks


def _merge_short_section_chunks(
    parsed: ParsedDocument,
    chunks: list[ChunkDraft],
) -> list[ChunkDraft]:
    merged: list[ChunkDraft] = []
    for chunk in chunks:
        if not merged:
            merged.append(chunk)
            continue
        previous = merged[-1]
        if (
            previous.page_no == chunk.page_no
            and previous.section != chunk.section
            and previous.short_chunk
            and chunk.short_chunk
            and chunk.char_start == previous.char_end + 2
            and chunk.char_end - previous.char_start <= CHUNK_MAX_CHARS
        ):
            sections = []
            for section in (previous.section, chunk.section):
                if section and section not in sections:
                    sections.append(section)
            merged[-1] = _draft(
                parsed,
                previous.char_start,
                chunk.char_end,
                previous.page_no,
                "；".join(sections),
            )
        else:
            merged.append(chunk)
    return merged


def build_chunks(
    parsed: ParsedDocument,
    merge_short_sections: bool = False,
) -> list[ChunkDraft]:
    chunks: list[ChunkDraft] = []
    text_segments: list[_Segment] = []
    text_page = 0
    text_section = ""

    def flush_text() -> None:
        nonlocal text_segments
        if text_segments:
            chunks.extend(
                _text_chunks(
                    parsed,
                    text_segments,
                    text_page,
                    text_section,
                )
            )
            text_segments = []

    for block in parsed.blocks:
        key = (block.page_no, block.section)
        if (block.page_no, block.section) != (text_page, text_section):
            flush_text()
            text_page, text_section = key
        if block.kind == "table":
            if len(block.text) <= CHUNK_MAX_CHARS:
                text_segments.append(
                    _Segment(
                        char_start=block.char_start,
                        char_end=block.char_end,
                        text=block.text,
                    )
                )
            else:
                flush_text()
                chunks.extend(_table_chunks(parsed, block))
        else:
            text_segments.extend(_text_segments(block))
    flush_text()

    if merge_short_sections:
        chunks = _merge_short_section_chunks(parsed, chunks)

    parsed.warnings[:] = [
        warning for warning in parsed.warnings if warning != "short_chunk"
    ]
    if any(chunk.short_chunk for chunk in chunks):
        parsed.warnings.append("short_chunk")
    return chunks

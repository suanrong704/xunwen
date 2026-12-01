from __future__ import annotations

from backend.config import CITATION_QUOTE_MAX_CHARS
from backend.models import CitationEvent
from backend.services.retriever import SearchCandidate


def quote_window(
    text: str,
    query_tokens: list[str],
    max_chars: int,
) -> str:
    if max_chars <= 0 or not text:
        return ""
    if len(text) <= max_chars:
        return text

    folded = text.casefold()
    match_start = None
    match_length = 0
    for token in query_tokens:
        if not token:
            continue
        position = folded.find(token.casefold())
        if position < 0:
            continue
        if match_start is None or position < match_start:
            match_start = position
            match_length = len(token)
    if match_start is None:
        return text[:max_chars]

    before = max(0, (max_chars - min(match_length, max_chars)) // 2)
    start = max(0, match_start - before)
    end = min(len(text), start + max_chars)
    if end - start < max_chars:
        start = max(0, end - max_chars)
    return text[start:end]


def citation_event(
    candidate: SearchCandidate,
    n: int,
    query_tokens: list[str],
) -> CitationEvent:
    return CitationEvent(
        n=n,
        chunk_id=candidate.chunk_id,
        doc=candidate.document_name,
        page=candidate.page_no,
        section=candidate.section,
        quote=quote_window(
            candidate.text,
            query_tokens,
            CITATION_QUOTE_MAX_CHARS,
        ),
        score=candidate.score_norm,
    )

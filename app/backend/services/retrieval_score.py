from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class CoverageScore:
    coverage: float
    hits: int


def idf(df: int, chunk_count: int) -> float:
    return math.log((chunk_count + 1) / (df + 1)) + 1.0


def score_chunk(
    query_tokens: Iterable[str],
    chunk_tokens: Iterable[str],
    section_tokens: Iterable[str],
    token_df: Mapping[str, int],
    chunk_count: int,
    section_title_weight: float,
) -> CoverageScore:
    query = set(query_tokens)
    chunk = set(chunk_tokens)
    section = set(section_tokens)
    if not query:
        return CoverageScore(coverage=0.0, hits=0)

    total_weight = sum(idf(token_df.get(token, 0), chunk_count) for token in query)
    matched_weight = 0.0
    hits = 0
    for token in query:
        if token not in chunk and token not in section:
            continue
        hits += 1
        token_weight = idf(token_df.get(token, 0), chunk_count)
        matched_weight += (
            token_weight * section_title_weight
            if token in section
            else token_weight
        )
    coverage = matched_weight / total_weight if total_weight else 0.0
    return CoverageScore(coverage=coverage, hits=hits)


def ranking_key(
    score: CoverageScore,
    bm25_order_score: float,
    document_name: str,
    page_no: int,
) -> tuple[float, int, float, str, int]:
    """Ascending sort key. SQLite bm25() is already negative-is-better."""
    return (
        -score.coverage,
        -score.hits,
        bm25_order_score,
        document_name.casefold(),
        page_no,
    )

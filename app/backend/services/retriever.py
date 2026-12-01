from __future__ import annotations

from dataclasses import dataclass

from backend.config import (
    MAX_TOP_K,
    RAG_COVERAGE_IDF_MIN,
    RAG_MIN_HITS,
    SECTION_TITLE_IDF_WEIGHT,
)
from backend.services.retrieval_score import CoverageScore, ranking_key, score_chunk
from backend.services.tokenizer import normalize_tokens


@dataclass(frozen=True)
class SearchCandidate:
    chunk_id: str
    document_id: str
    document_name: str
    seq: int
    text: str
    page_no: int
    section: str
    char_start: int
    char_end: int
    bm25_score: float
    score_norm: float
    coverage_idf: float
    hits: int


def _fts_query(tokens: list[str]) -> str:
    return " OR ".join(
        f'"{token.replace(chr(34), chr(34) * 2)}"' for token in tokens
    )


def search(conn, workspace_id: str, query: str, top_k: int) -> list[SearchCandidate]:
    limit = max(0, min(int(top_k), MAX_TOP_K))
    query_tokens = list(dict.fromkeys(normalize_tokens(query)))
    if limit == 0 or not query_tokens:
        return []

    chunk_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM chunks c
        JOIN documents d ON d.id=c.document_id
        WHERE c.workspace_id=? AND d.status='ready'
        """,
        (workspace_id,),
    ).fetchone()[0]
    if chunk_count == 0:
        return []

    token_df = {
        row["token"]: row["df"]
        for row in conn.execute(
            "SELECT token, df FROM token_df WHERE workspace_id=?",
            (workspace_id,),
        )
    }
    rows = conn.execute(
        """
        SELECT
          c.id AS chunk_id, c.document_id, d.filename AS document_name,
          c.seq, c.text, c.page_no, COALESCE(c.section, '') AS section,
          c.char_start, c.char_end,
          chunks_fts.text_tokens AS token_text,
          bm25(chunks_fts) AS bm25_score
        FROM chunks_fts
        JOIN chunks c ON c.rowid=chunks_fts.rowid
        JOIN documents d ON d.id=c.document_id
        WHERE chunks_fts MATCH ?
          AND c.workspace_id=?
          AND d.status='ready'
        ORDER BY
          bm25_score ASC,
          d.filename COLLATE NOCASE ASC,
          c.page_no ASC,
          c.seq ASC,
          c.id ASC
        LIMIT ?
        """,
        (_fts_query(query_tokens), workspace_id, limit),
    ).fetchall()
    if not rows:
        return []

    bm25_values = [float(row["bm25_score"]) for row in rows]
    min_score = min(bm25_values)
    max_score = max(bm25_values)
    candidates: list[SearchCandidate] = []
    for row in rows:
        chunk_tokens = str(row["token_text"]).split()
        section_tokens = normalize_tokens(row["section"])
        coverage = score_chunk(
            query_tokens,
            chunk_tokens,
            section_tokens,
            token_df,
            chunk_count,
            SECTION_TITLE_IDF_WEIGHT,
        )
        bm25_score = float(row["bm25_score"])
        score_norm = (
            1.0
            if max_score == min_score
            else 1.0 - (bm25_score - min_score) / (max_score - min_score)
        )
        candidates.append(
            SearchCandidate(
                chunk_id=row["chunk_id"],
                document_id=row["document_id"],
                document_name=row["document_name"],
                seq=row["seq"],
                text=row["text"],
                page_no=row["page_no"],
                section=row["section"],
                char_start=row["char_start"],
                char_end=row["char_end"],
                bm25_score=bm25_score,
                score_norm=score_norm,
                coverage_idf=coverage.coverage,
                hits=coverage.hits,
            )
        )
    candidates.sort(
        key=lambda candidate: ranking_key(
            _coverage(candidate),
            candidate.bm25_score,
            candidate.document_name,
            candidate.page_no,
        )
    )
    return candidates


def _coverage(candidate: SearchCandidate):
    return CoverageScore(candidate.coverage_idf, candidate.hits)


def evidence_state(
    candidates: list[SearchCandidate],
    query: str,
    web: bool = False,
) -> str:
    query_tokens = set(normalize_tokens(query))
    if not query_tokens or not candidates:
        return "none"
    required_hits = min(RAG_MIN_HITS, len(query_tokens))
    best = min(
        candidates,
        key=lambda candidate: ranking_key(
            _coverage(candidate),
            candidate.bm25_score,
            candidate.document_name,
            candidate.page_no,
        ),
    )
    if best.coverage_idf >= RAG_COVERAGE_IDF_MIN and best.hits >= required_hits:
        return "kb"
    if web:
        return "web"
    return "none"


def vector(*_args, **_kwargs):
    raise NotImplementedError("P0 does not implement vector retrieval")

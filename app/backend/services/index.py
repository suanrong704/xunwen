from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass

from backend.services.chunker import ChunkDraft
from backend.services.tokenizer import normalize_tokens


class IndexInconsistencyError(RuntimeError):
    pass


@dataclass(frozen=True)
class IndexResult:
    indexed_count: int
    skipped_count: int


@contextmanager
def indexing_transaction(conn):
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def adjust_token_df(
    conn,
    workspace_id: str,
    deltas: Mapping[str, int],
    now: str,
) -> None:
    for token, delta in deltas.items():
        if delta >= 0:
            continue
        row = conn.execute(
            "SELECT df FROM token_df WHERE workspace_id=? AND token=?",
            (workspace_id, token),
        ).fetchone()
        if row is None or row["df"] < 1 or row["df"] + delta < 0:
            raise IndexInconsistencyError(
                f"token_df for {workspace_id}/{token} cannot apply {delta}"
            )

    for token, delta in deltas.items():
        if delta < 0:
            conn.execute(
                """
                UPDATE token_df
                SET df=df+?, updated_at=?
                WHERE workspace_id=? AND token=?
                """,
                (delta, now, workspace_id, token),
            )
        else:
            conn.execute(
                """
                INSERT INTO token_df(workspace_id, token, df, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(workspace_id, token) DO UPDATE SET
                  df = token_df.df + excluded.df,
                  updated_at = excluded.updated_at
                """,
                (workspace_id, token, delta, now),
            )
    conn.execute(
        "DELETE FROM token_df WHERE workspace_id=? AND df<=0",
        (workspace_id,),
    )


def _document(conn, document_id: str):
    row = conn.execute(
        "SELECT workspace_id, status FROM documents WHERE id=?",
        (document_id,),
    ).fetchone()
    if row is None:
        raise IndexInconsistencyError(f"unknown document: {document_id}")
    return row


def _remove_document_chunks_locked(
    conn,
    document_id: str,
    now: str,
) -> int:
    document = _document(conn, document_id)
    chunk_count = conn.execute(
        "SELECT COUNT(*) FROM chunks WHERE document_id=?",
        (document_id,),
    ).fetchone()[0]
    rows = conn.execute(
        """
        SELECT c.rowid AS chunk_rowid, c.id AS chunk_id, f.text_tokens
        FROM chunks c
        JOIN chunks_fts f ON f.rowid=c.rowid
        WHERE c.document_id=?
        """,
        (document_id,),
    ).fetchall()
    if len(rows) != chunk_count:
        raise IndexInconsistencyError(
            f"chunk/FTS count mismatch for document: {document_id}"
        )
    if not rows:
        raise IndexInconsistencyError(
            f"document has no indexed chunks: {document_id}"
        )
    token_sets: list[set[str]] = []
    for row in rows:
        tokens = set(str(row["text_tokens"]).split())
        token_sets.append(tokens)
        if not tokens:
            raise IndexInconsistencyError(
                f"chunk has no indexed tokens: {row['chunk_id']}"
            )
    deltas: Counter[str] = Counter()
    for tokens in token_sets:
        deltas.update({token: -1 for token in tokens})
    adjust_token_df(conn, document["workspace_id"], deltas, now)

    rowids = [row["chunk_rowid"] for row in rows]
    placeholders = ",".join("?" for _ in rowids)
    conn.execute(
        f"DELETE FROM chunks_fts WHERE rowid IN ({placeholders})",
        rowids,
    )
    conn.execute("DELETE FROM chunks WHERE document_id=?", (document_id,))
    return len(rows)


def remove_document_chunks(conn, document_id: str, now: str) -> int:
    with indexing_transaction(conn):
        return _remove_document_chunks_locked(conn, document_id, now)


def _update_document_and_job(
    conn,
    document_id: str,
    status: str,
    progress: int,
    err: str | None,
    now: str,
    page_count: int | None = None,
) -> None:
    if page_count is None:
        conn.execute(
            "UPDATE documents SET status=?, err=? WHERE id=?",
            (status, err, document_id),
        )
    else:
        conn.execute(
            """
            UPDATE documents
            SET status=?, page_count=?, err=?
            WHERE id=?
            """,
            (status, page_count, err, document_id),
        )
    finished_at = now if status in {"ready", "failed"} else None
    conn.execute(
        """
        UPDATE jobs
        SET status=?, progress=?, err=?, finished_at=?
        WHERE document_id=?
        """,
        (status, progress, err, finished_at, document_id),
    )


def replace_document_chunks(
    conn,
    document_id: str,
    chunks: Sequence[ChunkDraft],
    page_count: int,
    now: str,
) -> IndexResult:
    with indexing_transaction(conn):
        document = _document(conn, document_id)
        existing = conn.execute(
            "SELECT COUNT(*) FROM chunks WHERE document_id=?",
            (document_id,),
        ).fetchone()[0]
        if existing:
            _remove_document_chunks_locked(conn, document_id, now)
        elif document["status"] == "ready":
            raise IndexInconsistencyError(
                f"ready document has no indexed chunks: {document_id}"
            )

        prepared: list[tuple[ChunkDraft, list[str]]] = []
        skipped_count = 0
        for chunk in chunks:
            tokens = normalize_tokens(chunk.text)
            if not tokens:
                skipped_count += 1
                continue
            prepared.append((chunk, tokens))

        if not prepared:
            _update_document_and_job(
                conn,
                document_id,
                "failed",
                60,
                "empty_text",
                now,
                page_count,
            )
            return IndexResult(0, skipped_count)

        deltas: Counter[str] = Counter()
        for seq, (chunk, tokens) in enumerate(prepared, start=1):
            cursor = conn.execute(
                """
                INSERT INTO chunks(
                    id, document_id, workspace_id, seq, text, page_no,
                    section, char_start, char_end, tokens
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"{document_id}:{seq}",
                    document_id,
                    document["workspace_id"],
                    seq,
                    chunk.text,
                    chunk.page_no,
                    chunk.section,
                    chunk.char_start,
                    chunk.char_end,
                    chunk.tokens,
                ),
            )
            conn.execute(
                "INSERT INTO chunks_fts(rowid, text_tokens) VALUES (?, ?)",
                (cursor.lastrowid, " ".join(tokens)),
            )
            deltas.update({token: 1 for token in set(tokens)})

        adjust_token_df(conn, document["workspace_id"], deltas, now)
        _update_document_and_job(
            conn,
            document_id,
            "ready",
            100,
            None,
            now,
            page_count,
        )
        return IndexResult(len(prepared), skipped_count)


def mark_document_failed(
    conn,
    document_id: str,
    code: str,
    now: str,
) -> None:
    with indexing_transaction(conn):
        existing = conn.execute(
            "SELECT COUNT(*) FROM chunks WHERE document_id=?",
            (document_id,),
        ).fetchone()[0]
        if existing:
            _remove_document_chunks_locked(conn, document_id, now)
        _update_document_and_job(
            conn,
            document_id,
            "failed",
            60,
            code,
            now,
        )

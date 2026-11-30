from __future__ import annotations

from pathlib import Path

from backend.auth import utc_now
from backend.db import connect


ALLOWED_TRANSITIONS = {
    "pending": {"parsing", "failed"},
    "parsing": {"chunking", "failed"},
    "chunking": {"ready", "failed"},
    "ready": set(),
    "failed": set(),
}


class JobStateError(RuntimeError):
    pass


def recover_interrupted_jobs(db_path: Path) -> int:
    conn = connect(Path(db_path))
    try:
        now = utc_now()
        with conn:
            job_count = conn.execute(
                """
                SELECT COUNT(*) FROM jobs
                WHERE status IN ('pending', 'parsing', 'chunking')
                """
            ).fetchone()[0]
            conn.execute(
                """
                UPDATE jobs
                SET status='failed', err='job_interrupted', finished_at=?
                WHERE status IN ('pending', 'parsing', 'chunking')
                """,
                (now,),
            )
            conn.execute(
                """
                UPDATE documents
                SET status='failed', err='job_interrupted'
                WHERE status IN ('pending', 'parsing', 'chunking')
                """
            )
        return int(job_count)
    finally:
        conn.close()


def transition_job(
    conn,
    job_id: str,
    new_status: str,
    progress: int | None = None,
    err: str | None = None,
) -> None:
    row = conn.execute(
        "SELECT status, document_id FROM jobs WHERE id=?",
        (job_id,),
    ).fetchone()
    if row is None:
        raise JobStateError(f"unknown job: {job_id}")
    current = row["status"]
    if new_status not in ALLOWED_TRANSITIONS[current]:
        raise JobStateError(f"invalid job transition: {current} -> {new_status}")
    now = utc_now()
    finished_at = now if new_status in {"ready", "failed"} else None
    conn.execute(
        """
        UPDATE jobs
        SET status=?, progress=COALESCE(?, progress), err=?, finished_at=COALESCE(?, finished_at)
        WHERE id=?
        """,
        (new_status, progress, err, finished_at, job_id),
    )
    conn.execute(
        "UPDATE documents SET status=?, err=? WHERE id=?",
        (new_status, err, row["document_id"]),
    )

from __future__ import annotations

import logging
import json
import os
import queue
import subprocess
import sys
import threading
import time
from collections.abc import Callable

from backend.auth import utc_now
from backend.config import PARSE_TIMEOUT_SECONDS, Settings
from backend.db import connect
from backend.services.chunker import build_chunks
from backend.services.index import mark_document_failed, replace_document_chunks
from backend.services.jobs import transition_job
from backend.services.parsed import read_parsed, write_parsed

logger = logging.getLogger(__name__)


from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[2]


class ParseExecutionError(RuntimeError):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


def run_parse_subprocess(
    settings: Settings,
    payload: dict,
    timeout: int | float = PARSE_TIMEOUT_SECONDS,
) -> None:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    command = [
        sys.executable,
        "-m",
        "backend.workers.parse_worker",
        "--payload-json",
        json.dumps(payload, ensure_ascii=False),
    ]
    try:
        process = subprocess.run(
            command,
            cwd=APP_ROOT,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except subprocess.TimeoutExpired:
        raise ParseExecutionError("parse_timeout", "文档解析超时。") from None
    if process.returncode == 0:
        return
    result = {}
    lines = [line for line in process.stdout.splitlines() if line.strip()]
    if lines:
        try:
            result = json.loads(lines[-1])
        except json.JSONDecodeError:
            result = {}
    raise ParseExecutionError(
        result.get("code", "parse_failed"),
        result.get("message", "文档解析失败。"),
    )


def process_document_job(job_id: str, settings: Settings) -> None:
    conn = connect(settings.db_path)
    try:
        job = conn.execute(
            """
            SELECT j.document_id, d.path
            FROM jobs j
            JOIN documents d ON d.id=j.document_id
            WHERE j.id=?
            """,
            (job_id,),
        ).fetchone()
        if job is None:
            return
        source_path = settings.data_dir / "files" / job["path"]
        extension = Path(job["path"]).suffix.lower().lstrip(".")
        with conn:
            transition_job(conn, job_id, "parsing", progress=5)
        payload = {
            "doc_id": job["document_id"],
            "workspace_id": conn.execute(
                "SELECT workspace_id FROM documents WHERE id=?",
                (job["document_id"],),
            ).fetchone()[0],
            "source_path": str(source_path),
            "extension": extension,
            "output_dir": str(settings.data_dir / "parsed"),
        }
        try:
            run_parse_subprocess(settings, payload)
        except ParseExecutionError as exc:
            mark_document_failed(conn, job["document_id"], exc.code, utc_now())
            return
        except Exception:
            logger.exception("parse runner failed unexpectedly for job %s", job_id)
            mark_document_failed(
                conn,
                job["document_id"],
                "parse_failed",
                utc_now(),
            )
            return
        try:
            with conn:
                transition_job(conn, job_id, "chunking", progress=60)
            output_dir = settings.data_dir / "parsed"
            parsed = read_parsed(output_dir, job["document_id"])
            warnings_before = list(parsed.warnings)
            chunks = build_chunks(
                parsed,
                merge_short_sections=(extension == "docx"),
            )
            result = replace_document_chunks(
                conn,
                job["document_id"],
                chunks,
                parsed.page_count,
                utc_now(),
            )
            if result.skipped_count:
                logger.warning(
                    "skipped %d empty-text chunks for document %s",
                    result.skipped_count,
                    job["document_id"],
                )
                if "empty_text_chunk_skipped" not in parsed.warnings:
                    parsed.warnings.append("empty_text_chunk_skipped")
            if parsed.warnings != warnings_before:
                write_parsed(parsed, output_dir, job["document_id"])
        except Exception:
            logger.exception("document indexing failed for job %s", job_id)
            mark_document_failed(
                conn,
                job["document_id"],
                "parse_failed",
                utc_now(),
            )
    finally:
        conn.close()


class ParseQueue:
    def __init__(
        self,
        settings: Settings,
        runner: Callable[[str, Settings], None] | None = None,
    ):
        self.settings = settings
        self.runner = runner or process_document_job
        self._queue: queue.Queue[str | None] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._condition = threading.Condition()
        self._active = 0
        self._outstanding = 0
        self.max_active = 0

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(
            target=self._run,
            name="xunwen-parse-worker",
            daemon=True,
        )
        self._thread.start()

    def stop(self) -> None:
        if self._thread is None:
            return
        self._queue.put(None)
        self._thread.join(timeout=5)
        self._thread = None

    def enqueue(self, job_id: str) -> None:
        with self._condition:
            self._outstanding += 1
        self._queue.put(job_id)

    def wait_until_idle(self, timeout: float = 5.0) -> bool:
        deadline = time.monotonic() + timeout
        with self._condition:
            while self._outstanding:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                self._condition.wait(remaining)
        return True

    def _run(self) -> None:
        while True:
            job_id = self._queue.get()
            if job_id is None:
                self._queue.task_done()
                break
            with self._condition:
                self._active += 1
                self.max_active = max(self.max_active, self._active)
            try:
                self.runner(job_id, self.settings)
            except Exception:
                logger.exception("parse worker failed for job %s", job_id)
            finally:
                with self._condition:
                    self._active -= 1
                    self._outstanding -= 1
                    self._condition.notify_all()
                self._queue.task_done()

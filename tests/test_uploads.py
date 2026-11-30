import json
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.auth import utc_now
from backend.config import Settings
from backend.db import connect
from backend.main import create_app
from backend.services.parse_queue import process_document_job
from backend.services.jobs import recover_interrupted_jobs
from backend.services.parse_queue import ParseQueue


def make_settings(tmp: str) -> Settings:
    settings = Settings.load(Path(tmp) / ".env")
    return replace(
        settings,
        data_dir=Path(tmp),
        db_path=Path(tmp) / "test.db",
        jwt_secret="",
    )


def register(client: TestClient, email: str) -> dict[str, str]:
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "password123"},
    )
    return {"Authorization": f"Bearer {response.json()['token']}"}


def wait_for_terminal(client, headers, job_id, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        response = client.get(f"/api/jobs/{job_id}", headers=headers)
        if response.status_code == 200 and response.json()["status"] in {
            "ready",
            "failed",
        }:
            return response.json()
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} did not terminate")


class UploadTest(unittest.TestCase):
    def test_upload_boundaries_and_document_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            app = create_app(settings, parse_runner=lambda job_id, s: None)
            with TestClient(app) as client:
                headers = register(client, "upload@example.com")
                workspace = client.post(
                    "/api/workspaces",
                    headers=headers,
                    json={"name": "制度资料", "scenario": "study"},
                ).json()
                workspace_id = workspace["id"]

                invalid = client.post(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                    files={"file": ("bad.exe", b"bad", "application/octet-stream")},
                )
                self.assertEqual(invalid.status_code, 422)
                self.assertEqual(invalid.json()["error"]["code"], "invalid_file_type")

                with patch("backend.routers.documents.MAX_UPLOAD_BYTES", 10):
                    oversized = client.post(
                        f"/api/workspaces/{workspace_id}/documents",
                        headers=headers,
                        files={"file": ("large.pdf", b"x" * 11, "application/pdf")},
                    )
                self.assertEqual(oversized.status_code, 422)
                self.assertEqual(oversized.json()["error"]["code"], "file_too_large")

                uploaded = client.post(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                    files={"file": ("中文制度.pdf", b"%PDF-1.4", "application/pdf")},
                )
                self.assertEqual(uploaded.status_code, 202)
                doc_id = uploaded.json()["doc_id"]
                job_id = uploaded.json()["job_id"]

                conn = connect(settings.db_path)
                try:
                    row = conn.execute(
                        "SELECT filename, path FROM documents WHERE id=?",
                        (doc_id,),
                    ).fetchone()
                finally:
                    conn.close()
                self.assertEqual(row["filename"], "中文制度.pdf")
                self.assertEqual(row["path"], f"{workspace_id}/{doc_id}.pdf")
                self.assertTrue((settings.data_dir / "files" / row["path"]).exists())

                documents = client.get(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                )
                self.assertEqual(documents.status_code, 200)
                self.assertEqual(documents.json()[0]["id"], doc_id)

                job = client.get(f"/api/jobs/{job_id}", headers=headers)
                self.assertEqual(job.status_code, 200)
                self.assertIn(job.json()["status"], {"pending", "parsing", "chunking"})

                other_headers = register(client, "other-upload@example.com")
                self.assertEqual(
                    client.get(
                        f"/api/jobs/{job_id}",
                        headers=other_headers,
                    ).status_code,
                    404,
                )
                self.assertEqual(
                    client.get(
                        f"/api/workspaces/{workspace_id}/documents",
                        headers=other_headers,
                    ).status_code,
                    404,
                )
                self.assertEqual(
                    client.get(
                        f"/api/documents/{doc_id}/chunks",
                        headers=other_headers,
                    ).status_code,
                    404,
                )

    def test_real_parser_jobs_reach_terminal_states(self):
        fixtures = Path(__file__).resolve().parents[1] / "tests" / "fixtures"
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            with TestClient(create_app(settings)) as client:
                headers = register(client, "parser@example.com")
                workspace = client.post(
                    "/api/workspaces",
                    headers=headers,
                    json={"name": "解析测试", "scenario": "study"},
                ).json()
                workspace_id = workspace["id"]

                page7 = client.post(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                    files={
                        "file": (
                            "page7.pdf",
                            (fixtures / "page7.pdf").read_bytes(),
                            "application/pdf",
                        )
                    },
                ).json()
                page7_job = wait_for_terminal(client, headers, page7["job_id"])
                self.assertEqual(page7_job["status"], "ready")
                self.assertIsNone(page7_job["err"])
                documents = client.get(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                ).json()
                page7_document = next(
                    document
                    for document in documents
                    if document["id"] == page7["doc_id"]
                )
                self.assertEqual(page7_document["page_count"], 8)
                page7_chunks = client.get(
                    f"/api/documents/{page7['doc_id']}/chunks",
                    headers=headers,
                ).json()
                self.assertTrue(
                    any(chunk["page_no"] == 7 for chunk in page7_chunks)
                )

                short_text = client.post(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                    files={
                        "file": (
                            "短文本.txt",
                            "短文本。".encode("utf-8"),
                            "text/plain",
                        )
                    },
                ).json()
                short_job = wait_for_terminal(
                    client,
                    headers,
                    short_text["job_id"],
                )
                self.assertEqual(short_job["status"], "ready")
                short_chunks = client.get(
                    f"/api/documents/{short_text['doc_id']}/chunks",
                    headers=headers,
                ).json()
                self.assertEqual(len(short_chunks), 1)
                meta_path = (
                    settings.data_dir
                    / "parsed"
                    / f"{short_text['doc_id']}.meta.json"
                )
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                self.assertIn("short_chunk", meta["warnings"])

                scanned = client.post(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                    files={
                        "file": (
                            "scanned.pdf",
                            (fixtures / "scanned-single.pdf").read_bytes(),
                            "application/pdf",
                        )
                    },
                ).json()
                scanned_job = wait_for_terminal(client, headers, scanned["job_id"])
                self.assertEqual(scanned_job["status"], "failed")
                self.assertEqual(scanned_job["err"], "ocr_required")


class ParseQueueTest(unittest.TestCase):
    def test_queue_never_runs_more_than_one_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            lock = threading.Lock()
            active = 0
            max_seen = 0
            seen = []

            def runner(job_id: str, _settings: Settings):
                nonlocal active, max_seen
                with lock:
                    active += 1
                    max_seen = max(max_seen, active)
                time.sleep(0.1)
                with lock:
                    seen.append(job_id)
                    active -= 1

            queue = ParseQueue(settings, runner)
            queue.start()
            try:
                queue.enqueue("job-1")
                queue.enqueue("job-2")
                self.assertTrue(queue.wait_until_idle(3))
            finally:
                queue.stop()
            self.assertEqual(max_seen, 1)
            self.assertEqual(sorted(seen), ["job-1", "job-2"])


class JobRecoveryTest(unittest.TestCase):
    def test_recover_interrupted_jobs_marks_jobs_and_documents_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            app = create_app(settings, parse_runner=lambda job_id, s: None)
            with TestClient(app):
                conn = sqlite3.connect(settings.db_path)
                try:
                    conn.execute("PRAGMA foreign_keys=ON")
                    tenant_id = "tenant-recover"
                    user_id = "user-recover"
                    workspace_id = "workspace-recover"
                    document_id = "doc-recover"
                    job_id = "job-recover"
                    now = utc_now()
                    conn.execute(
                        "INSERT INTO tenants(id,name,plan,status,created_at) VALUES(?,?,?,?,?)",
                        (tenant_id, "个人空间", "free", "active", now),
                    )
                    conn.execute(
                        "INSERT INTO users(id,tenant_id,email,password_hash,role,created_at) VALUES(?,?,?,?,?,?)",
                        (user_id, tenant_id, "recover@example.com", "x", "owner", now),
                    )
                    conn.execute(
                        "INSERT INTO workspaces(id,tenant_id,name,scenario,created_at) VALUES(?,?,?,?,?)",
                        (workspace_id, tenant_id, "recover", "study", now),
                    )
                    conn.execute(
                        "INSERT INTO documents(id,workspace_id,filename,mime,size,path,status,created_at) VALUES(?,?,?,?,?,?,?,?)",
                        (document_id, workspace_id, "a.pdf", "application/pdf", 1, "x", "parsing", now),
                    )
                    conn.execute(
                        "INSERT INTO jobs(id,workspace_id,document_id,status,progress,created_at) VALUES(?,?,?,?,?,?)",
                        (job_id, workspace_id, document_id, "parsing", 20, now),
                    )
                    conn.commit()
                finally:
                    conn.close()

            self.assertEqual(recover_interrupted_jobs(settings.db_path), 1)
            conn = sqlite3.connect(settings.db_path)
            try:
                self.assertEqual(
                    conn.execute("SELECT status FROM jobs WHERE id=?", (job_id,)).fetchone()[0],
                    "failed",
                )
                self.assertEqual(
                    conn.execute(
                        "SELECT status FROM documents WHERE id=?",
                        (document_id,),
                    ).fetchone()[0],
                    "failed",
                )
                self.assertEqual(
                    conn.execute("SELECT err FROM jobs WHERE id=?", (job_id,)).fetchone()[0],
                    "job_interrupted",
                )
            finally:
                conn.close()

    def test_unexpected_runner_exception_becomes_parse_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            app = create_app(settings, parse_runner=lambda job_id, s: None)
            with TestClient(app):
                conn = sqlite3.connect(settings.db_path)
                try:
                    conn.execute("PRAGMA foreign_keys=ON")
                    now = utc_now()
                    conn.execute(
                        "INSERT INTO tenants(id,name,plan,status,created_at) VALUES('t','个人空间','free','active',?)",
                        (now,),
                    )
                    conn.execute(
                        "INSERT INTO users(id,tenant_id,email,password_hash,role,created_at) VALUES('u','t','u@example.com','x','owner',?)",
                        (now,),
                    )
                    conn.execute(
                        "INSERT INTO workspaces(id,tenant_id,name,scenario,created_at) VALUES('w','t','w','study',?)",
                        (now,),
                    )
                    conn.execute(
                        "INSERT INTO documents(id,workspace_id,filename,mime,size,path,status,created_at) VALUES('d','w','a.pdf','application/pdf',1,'w/d.pdf','pending',?)",
                        (now,),
                    )
                    conn.execute(
                        "INSERT INTO jobs(id,workspace_id,document_id,status,progress,created_at) VALUES('j','w','d','pending',0,?)",
                        (now,),
                    )
                    conn.commit()
                finally:
                    conn.close()

                with (
                    self.assertLogs(
                        "backend.services.parse_queue",
                        level="ERROR",
                    ),
                    patch(
                        "backend.services.parse_queue.run_parse_subprocess",
                        side_effect=RuntimeError("boom"),
                    ),
                ):
                    process_document_job("j", settings)

            conn = sqlite3.connect(settings.db_path)
            try:
                row = conn.execute(
                    "SELECT status, err FROM jobs WHERE id='j'"
                ).fetchone()
                self.assertEqual(row, ("failed", "parse_failed"))
            finally:
                conn.close()


if __name__ == "__main__":
    unittest.main()

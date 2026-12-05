import sys
import sqlite3
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import Settings
from backend.db import connect
from backend.main import create_app


def make_settings(tmp: str) -> Settings:
    settings = Settings.load(Path(tmp) / ".env")
    return replace(
        settings,
        data_dir=Path(tmp),
        db_path=Path(tmp) / "test.db",
        jwt_secret="",
    )


def register_and_headers(client: TestClient, email: str) -> dict[str, str]:
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "password123"},
    )
    return {"Authorization": f"Bearer {response.json()['token']}"}


class WorkspaceTest(unittest.TestCase):
    def test_create_list_infer_and_delete_with_tenant_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            with TestClient(create_app(make_settings(tmp))) as client:
                a_headers = register_and_headers(client, "a@example.com")
                b_headers = register_and_headers(client, "b@example.com")

                created = client.post(
                    "/api/workspaces",
                    headers=a_headers,
                    json={"name": "求职岗位资料"},
                )
                self.assertEqual(created.status_code, 201)
                workspace = created.json()
                self.assertEqual(workspace["scenario"], "job")

                a_list = client.get("/api/workspaces", headers=a_headers)
                self.assertEqual([item["id"] for item in a_list.json()], [workspace["id"]])

                b_list = client.get("/api/workspaces", headers=b_headers)
                self.assertEqual(b_list.json(), [])
                self.assertEqual(
                    client.delete(
                        f"/api/workspaces/{workspace['id']}",
                        headers=b_headers,
                    ).status_code,
                    404,
                )
                self.assertEqual(
                    client.delete(
                        f"/api/workspaces/{workspace['id']}",
                        headers=a_headers,
                    ).status_code,
                    200,
                )

    def test_invalid_scenario_is_422(self):
        with tempfile.TemporaryDirectory() as tmp:
            with TestClient(create_app(make_settings(tmp))) as client:
                headers = register_and_headers(client, "c@example.com")
                response = client.post(
                    "/api/workspaces",
                    headers=headers,
                    json={"name": "bad", "scenario": "work"},
                )
                self.assertEqual(response.status_code, 422)
                self.assertEqual(response.json()["error"]["code"], "validation_error")

    def test_delete_workspace_with_documents_cleans_db_and_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            with TestClient(create_app(settings)) as client:
                headers = register_and_headers(client, "delete@example.com")
                workspace = client.post(
                    "/api/workspaces",
                    headers=headers,
                    json={"name": "待删除工作区", "scenario": "study"},
                ).json()
                workspace_id = workspace["id"]

                project_root = Path(__file__).resolve().parents[1]
                del project_root
                file_dir = settings.data_dir / "files" / workspace_id
                file_dir.mkdir(parents=True)
                (file_dir / "doc.txt").write_text("test", encoding="utf-8")

                conn = connect(settings.db_path)
                try:
                    user_id = conn.execute("SELECT id FROM users").fetchone()[0]
                    document_id = "doc-delete"
                    job_id = "job-delete"
                    chunk_id = "chunk-delete"
                    conn.execute(
                        """
                        INSERT INTO documents(
                            id, workspace_id, filename, mime, size, path,
                            status, page_count, err, created_at
                        ) VALUES (?, ?, 'doc.txt', 'text/plain', 4, ?, 'ready', 1, NULL, ?)
                        """,
                        (
                            document_id,
                            workspace_id,
                            f"{workspace_id}/{document_id}.txt",
                            "2026-12-01T00:00:00Z",
                        ),
                    )
                    conn.execute(
                        """
                        INSERT INTO jobs(
                            id, workspace_id, document_id, status, progress,
                            err, created_at, started_at, finished_at
                        ) VALUES (?, ?, ?, 'ready', 100, NULL, ?, ?, ?)
                        """,
                        (
                            job_id,
                            workspace_id,
                            document_id,
                            "2026-12-01T00:00:00Z",
                            "2026-12-01T00:00:00Z",
                            "2026-12-01T00:00:01Z",
                        ),
                    )
                    cursor = conn.execute(
                        """
                        INSERT INTO chunks(
                            id, document_id, workspace_id, seq, text, page_no,
                            section, char_start, char_end, tokens
                        ) VALUES (?, ?, ?, 1, 'test', 1, '', 0, 4, 1)
                        """,
                        (chunk_id, document_id, workspace_id),
                    )
                    conn.execute(
                        "INSERT INTO chunks_fts(rowid, text_tokens) VALUES (?, ?)",
                        (cursor.lastrowid, "test"),
                    )
                    conn.execute(
                        """
                        INSERT INTO token_df(workspace_id, token, df, updated_at)
                        VALUES (?, 'test', 1, ?)
                        """,
                        (workspace_id, "2026-12-01T00:00:00Z"),
                    )
                    conn.execute(
                        """
                        INSERT INTO messages(
                            id, workspace_id, user_id, role, content, state,
                            created_at
                        ) VALUES (
                            'message-user', ?, ?, 'user', '问题',
                            NULL, '2026-12-01T00:00:00Z'
                        )
                        """,
                        (workspace_id, user_id),
                    )
                    conn.execute(
                        """
                        INSERT INTO messages(
                            id, workspace_id, user_id, role, content, state,
                            created_at
                        ) VALUES (
                            'message-assistant', ?, ?, 'assistant', '回答',
                            'kb', '2026-12-01T00:00:01Z'
                        )
                        """,
                        (workspace_id, user_id),
                    )
                    conn.execute(
                        """
                        INSERT INTO citations(
                            id, message_id, chunk_id, score, page_no, section,
                            quote
                        ) VALUES (
                            'citation-delete', 'message-assistant',
                            'chunk-delete', 1.0, 1, '', 'test'
                        )
                        """
                    )
                    conn.execute(
                        """
                        INSERT INTO web_sources(
                            id, message_id, ordinal, title, url, quote
                        ) VALUES (
                            'web-delete', 'message-assistant', 1,
                            'test', 'https://example.com', 'quote'
                        )
                        """
                    )
                    conn.execute(
                        """
                        INSERT INTO summaries(
                            id, workspace_id, document_id, text, status,
                            edited, err, created_at, updated_at
                        ) VALUES (
                            'summary-delete', ?, 'doc-delete', 'summary',
                            'ready', 0, NULL,
                            '2026-12-01T00:00:00Z',
                            '2026-12-01T00:00:00Z'
                        )
                        """,
                        (workspace_id,),
                    )
                    conn.execute(
                        """
                        INSERT INTO shares(
                            id, workspace_id, slug, expires_at, enabled,
                            created_at
                        ) VALUES (
                            'share-delete', ?, 'slug-delete',
                            '2026-12-08T00:00:00Z', 1,
                            '2026-12-01T00:00:00Z'
                        )
                        """,
                        (workspace_id,),
                    )
                    conn.execute(
                        """
                        INSERT INTO api_tokens(
                            id, tenant_id, workspace_id, name, hash, created_at
                        ) SELECT
                            'token-delete', tenant_id, ?, 'test',
                            'hash-delete', '2026-12-01T00:00:00Z'
                        FROM users WHERE id=?
                        """,
                        (workspace_id, user_id),
                    )
                    conn.execute(
                        """
                        INSERT INTO usage_events(
                            id, ts, tenant_id, user_id, workspace_id, action,
                            units, model_source, cost_est
                        ) SELECT
                            'usage-delete', '2026-12-01T00:00:00Z', tenant_id,
                            id, ?, 'test', 1, NULL, NULL
                        FROM users WHERE id=?
                        """,
                        (workspace_id, user_id),
                    )
                    conn.commit()
                finally:
                    conn.close()

                response = client.delete(
                    f"/api/workspaces/{workspace_id}",
                    headers=headers,
                )
                self.assertEqual(response.status_code, 200)
                self.assertFalse(file_dir.exists())

                conn = sqlite3.connect(settings.db_path)
                try:
                    queries = {
                        "documents": "SELECT COUNT(*) FROM documents WHERE workspace_id=?",
                        "jobs": "SELECT COUNT(*) FROM jobs WHERE workspace_id=?",
                        "chunks": "SELECT COUNT(*) FROM chunks WHERE workspace_id=?",
                        "token_df": "SELECT COUNT(*) FROM token_df WHERE workspace_id=?",
                        "messages": "SELECT COUNT(*) FROM messages WHERE workspace_id=?",
                        "citations": """
                            SELECT COUNT(*) FROM citations
                            WHERE message_id IN (
                              SELECT id FROM messages WHERE workspace_id=?
                            )
                        """,
                        "web_sources": """
                            SELECT COUNT(*) FROM web_sources
                            WHERE message_id IN (
                              SELECT id FROM messages WHERE workspace_id=?
                            )
                        """,
                        "summaries": "SELECT COUNT(*) FROM summaries WHERE workspace_id=?",
                        "shares": "SELECT COUNT(*) FROM shares WHERE workspace_id=?",
                        "api_tokens": "SELECT COUNT(*) FROM api_tokens WHERE workspace_id=?",
                        "usage_events": "SELECT COUNT(*) FROM usage_events WHERE workspace_id=?",
                        "workspaces": "SELECT COUNT(*) FROM workspaces WHERE id=?",
                    }
                    for table, query in queries.items():
                        count = conn.execute(query, (workspace_id,)).fetchone()[0]
                        self.assertEqual(count, 0, table)
                    self.assertEqual(
                        conn.execute(
                            "SELECT COUNT(*) FROM chunks_fts"
                        ).fetchone()[0],
                        0,
                    )
                finally:
                    conn.close()

    def test_file_cleanup_failure_does_not_rollback_workspace_deletion(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            with TestClient(create_app(settings)) as client:
                headers = register_and_headers(
                    client,
                    "cleanup-failure@example.com",
                )
                workspace = client.post(
                    "/api/workspaces",
                    headers=headers,
                    json={"name": "清理失败", "scenario": "study"},
                ).json()
                workspace_id = workspace["id"]
                file_dir = settings.data_dir / "files" / workspace_id
                file_dir.mkdir(parents=True)
                original = file_dir / "doc.txt"
                original.write_text("test", encoding="utf-8")

                def partial_cleanup(path):
                    original.unlink(missing_ok=True)
                    raise OSError("locked")

                with (
                    patch(
                        "backend.routers.workspaces.shutil.rmtree",
                        side_effect=partial_cleanup,
                    ),
                    self.assertLogs(
                        "backend.routers.workspaces",
                        level="ERROR",
                    ),
                ):
                    response = client.delete(
                        f"/api/workspaces/{workspace_id}",
                        headers=headers,
                    )

                self.assertEqual(response.status_code, 500)
                self.assertEqual(
                    response.json()["error"]["code"],
                    "internal_error",
                )

            conn = sqlite3.connect(settings.db_path)
            try:
                self.assertEqual(
                    conn.execute(
                        "SELECT COUNT(*) FROM workspaces WHERE id=?",
                        (workspace_id,),
                    ).fetchone()[0],
                    0,
                )
            finally:
                conn.close()


if __name__ == "__main__":
    unittest.main()

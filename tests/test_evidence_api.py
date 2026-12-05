import sys
import tempfile
import time
import unittest
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import CITATION_QUOTE_MAX_CHARS, Settings
from backend.db import connect
from backend.main import create_app

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def wait_terminal(client, headers, job_id, timeout=10.0):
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


class EvidenceApiTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.settings = Settings.load(Path(self.temp.name) / ".env")
        self.settings = replace(
            self.settings,
            data_dir=Path(self.temp.name),
            db_path=Path(self.temp.name) / "evidence.db",
            jwt_secret="",
        )
        self.app = create_app(self.settings)
        self.client = TestClient(self.app)
        self.client.__enter__()
        self.headers = self._register("evidence@example.com")
        workspace = self.client.post(
            "/api/workspaces",
            headers=self.headers,
            json={"name": "证据测试", "scenario": "study"},
        ).json()
        self.workspace_id = workspace["id"]
        uploaded = self.client.post(
            f"/api/workspaces/{self.workspace_id}/documents",
            headers=self.headers,
            files={
                "file": (
                    "page7.pdf",
                    (FIXTURES / "page7.pdf").read_bytes(),
                    "application/pdf",
                )
            },
        ).json()
        self.document_id = uploaded["doc_id"]
        self.assertEqual(
            wait_terminal(self.client, self.headers, uploaded["job_id"])["status"],
            "ready",
        )

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.temp.cleanup()

    def _register(self, email: str) -> dict[str, str]:
        response = self.client.post(
            "/api/auth/register",
            json={"email": email, "password": "password123"},
        )
        return {"Authorization": f"Bearer {response.json()['token']}"}

    def _evidence(self, question: str, top_k: int = 8):
        return self.client.post(
            f"/api/workspaces/{self.workspace_id}/evidence",
            headers=self.headers,
            json={"question": question, "top_k": top_k},
        )

    def test_kb_evidence_persists_citations_and_returns_chunk_detail(self):
        response = self._evidence("第 7 页规则是什么？")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["state"], "kb")
        self.assertTrue(1 <= len(body["citations"]) <= 4)
        first = body["citations"][0]
        self.assertEqual(first["n"], 1)
        self.assertEqual(first["page"], 7)
        self.assertLessEqual(len(first["quote"]), CITATION_QUOTE_MAX_CHARS)

        chunk = self.client.get(
            f"/api/chunks/{first['chunk_id']}",
            headers=self.headers,
        )
        self.assertEqual(chunk.status_code, 200)
        self.assertEqual(chunk.json()["page"], 7)
        self.assertGreater(len(chunk.json()["text"]), 0)

        conn = connect(self.settings.db_path)
        try:
            roles = [
                row["role"]
                for row in conn.execute(
                    "SELECT role FROM messages WHERE workspace_id=? ORDER BY rowid",
                    (self.workspace_id,),
                )
            ]
            citation_count = conn.execute(
                "SELECT COUNT(*) FROM citations WHERE message_id IN "
                "(SELECT id FROM messages WHERE workspace_id=?)",
                (self.workspace_id,),
            ).fetchone()[0]
        finally:
            conn.close()
        self.assertEqual(roles, ["user", "assistant"])
        self.assertEqual(citation_count, len(body["citations"]))

    def test_chunk_detail_rejects_other_tenant(self):
        body = self._evidence("第 7 页规则是什么？").json()
        other = self._register("other-evidence@example.com")

        response = self.client.get(
            f"/api/chunks/{body['citations'][0]['chunk_id']}",
            headers=other,
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["error"]["code"], "not_found")

    def test_none_and_top_k_limit(self):
        none = self._evidence("量子纠缠与星际殖民预算是什么？")
        self.assertEqual(none.status_code, 200)
        self.assertEqual(none.json()["state"], "none")
        self.assertEqual(none.json()["citations"], [])

        limited = self._evidence("第 7 页规则是什么？", top_k=1)
        self.assertEqual(limited.status_code, 200)
        self.assertEqual(len(limited.json()["citations"]), 1)


if __name__ == "__main__":
    unittest.main()

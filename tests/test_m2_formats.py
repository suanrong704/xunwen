import sys
import tempfile
import time
import unittest
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import Settings
from backend.main import create_app

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def wait_terminal(client, headers, job_id, timeout=15.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        job = client.get(f"/api/jobs/{job_id}", headers=headers).json()
        if job["status"] in {"ready", "failed"}:
            return job
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} did not terminate")


class AllFormatsEndToEndTest(unittest.TestCase):
    def test_all_m2_formats_upload_parse_and_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings.load(Path(tmp) / ".env")
            settings = replace(
                settings,
                data_dir=Path(tmp),
                db_path=Path(tmp) / "formats.db",
                jwt_secret="",
            )
            with TestClient(create_app(settings)) as client:
                registered = client.post(
                    "/api/auth/register",
                    json={
                        "email": "formats@example.com",
                        "password": "password123",
                    },
                ).json()
                headers = {
                    "Authorization": f"Bearer {registered['token']}"
                }
                workspace = client.post(
                    "/api/workspaces",
                    headers=headers,
                    json={"name": "格式验收", "scenario": "study"},
                ).json()
                workspace_id = workspace["id"]

                expected_pages = {
                    "page7.pdf": 8,
                    "policy.docx": 1,
                    "jobs.xlsx": 1,
                    "notes.csv": 1,
                    "deck.pptx": 3,
                    "plain.txt": 1,
                    "notes.md": 1,
                }
                for filename, page_count in expected_pages.items():
                    uploaded = client.post(
                        f"/api/workspaces/{workspace_id}/documents",
                        headers=headers,
                        files={
                            "file": (
                                filename,
                                (FIXTURES / filename).read_bytes(),
                                "application/octet-stream",
                            )
                        },
                    ).json()
                    job = wait_terminal(
                        client,
                        headers,
                        uploaded["job_id"],
                    )
                    self.assertEqual(job["status"], "ready", filename)
                    document = next(
                        item
                        for item in client.get(
                            f"/api/workspaces/{workspace_id}/documents",
                            headers=headers,
                        ).json()
                        if item["id"] == uploaded["doc_id"]
                    )
                    self.assertEqual(document["page_count"], page_count, filename)
                    chunks = client.get(
                        f"/api/documents/{uploaded['doc_id']}/chunks",
                        headers=headers,
                    ).json()
                    self.assertGreaterEqual(len(chunks), 1, filename)
                    self.assertTrue(
                        all(
                            1 <= chunk["page_no"] <= page_count
                            for chunk in chunks
                        ),
                        filename,
                    )


if __name__ == "__main__":
    unittest.main()

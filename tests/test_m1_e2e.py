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
from backend.services.parse_queue import process_document_job

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def wait_terminal(client, headers, job_id, timeout=15.0):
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


class M1EndToEndTest(unittest.TestCase):
    def test_core_ingestion_and_serialized_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings.load(Path(tmp) / ".env")
            settings = replace(
                settings,
                data_dir=Path(tmp),
                db_path=Path(tmp) / "e2e.db",
                jwt_secret="",
            )
            calls = []

            def delayed_runner(job_id, current_settings):
                calls.append(job_id)
                time.sleep(0.3)
                process_document_job(job_id, current_settings)

            app = create_app(settings, parse_runner=delayed_runner)
            with TestClient(app) as client:
                credentials = {
                    "email": "e2e@example.com",
                    "password": "password123",
                }
                registered = client.post("/api/auth/register", json=credentials)
                self.assertEqual(registered.status_code, 200)
                logged_in = client.post("/api/auth/login", json=credentials)
                self.assertEqual(logged_in.status_code, 200)
                headers = {
                    "Authorization": f"Bearer {logged_in.json()['token']}"
                }
                workspace = client.post(
                    "/api/workspaces",
                    headers=headers,
                    json={"name": "M1 E2E", "scenario": "study"},
                ).json()
                workspace_id = workspace["id"]

                pdf = (FIXTURES / "page7.pdf").read_bytes()
                uploaded = client.post(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                    files={"file": ("page7.pdf", pdf, "application/pdf")},
                ).json()
                page7_job = wait_terminal(
                    client,
                    headers,
                    uploaded["job_id"],
                )
                self.assertEqual(page7_job["status"], "ready")

                documents = client.get(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                ).json()
                document = next(
                    item for item in documents if item["id"] == uploaded["doc_id"]
                )
                self.assertEqual(document["page_count"], 8)
                chunks = client.get(
                    f"/api/documents/{uploaded['doc_id']}/chunks",
                    headers=headers,
                ).json()
                self.assertTrue(any(chunk["page_no"] == 7 for chunk in chunks))
                evidence = client.post(
                    f"/api/workspaces/{workspace_id}/evidence",
                    headers=headers,
                    json={"question": "第 7 页规则是什么？", "top_k": 8},
                ).json()
                self.assertEqual(evidence["state"], "kb")
                self.assertEqual(evidence["citations"][0]["page"], 7)

                scanned = client.post(
                    f"/api/workspaces/{workspace_id}/documents",
                    headers=headers,
                    files={
                        "file": (
                            "scanned.pdf",
                            (FIXTURES / "scanned-single.pdf").read_bytes(),
                            "application/pdf",
                        )
                    },
                ).json()
                scanned_job = wait_terminal(
                    client,
                    headers,
                    scanned["job_id"],
                )
                self.assertEqual(scanned_job["status"], "failed")
                self.assertEqual(scanned_job["err"], "ocr_required")

                queued = []
                for index in range(2):
                    queued.append(
                        client.post(
                            f"/api/workspaces/{workspace_id}/documents",
                            headers=headers,
                            files={
                                "file": (
                                    f"page7-{index}.pdf",
                                    pdf,
                                    "application/pdf",
                                )
                            },
                        ).json()
                    )
                states = [
                    wait_terminal(client, headers, item["job_id"])
                    for item in queued
                ]
                self.assertEqual(
                    [state["status"] for state in states],
                    ["ready", "ready"],
                )

            self.assertGreaterEqual(len(calls), 4)
            self.assertEqual(app.state.parse_queue.max_active, 1)


if __name__ == "__main__":
    unittest.main()

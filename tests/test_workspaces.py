import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import Settings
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


if __name__ == "__main__":
    unittest.main()

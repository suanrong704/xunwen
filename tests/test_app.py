import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import Settings
from backend.main import create_app


def test_settings(tmp: str) -> Settings:
    settings = Settings.load(Path(tmp) / ".env")
    return replace(
        settings,
        data_dir=Path(tmp),
        db_path=Path(tmp) / "test.db",
        jwt_secret="",
    )


class AppTest(unittest.TestCase):
    def test_health_home_and_static_are_public(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = test_settings(tmp)
            with TestClient(create_app(settings)) as client:
                health = client.get("/health")
                self.assertEqual(health.status_code, 200)
                self.assertEqual(
                    health.json(),
                    {"status": "ok", "version": "0.1.0"},
                )

                home = client.get("/")
                self.assertEqual(home.status_code, 200)
                self.assertIn("循文", home.text)
                self.assertIn("/vendor/pico/pico.min.css", home.text)

                self.assertEqual(client.get("/static/app.js").status_code, 200)
                self.assertEqual(
                    client.get("/vendor/pico/pico.min.css").status_code,
                    200,
                )

            secret_path = settings.data_dir / ".jwt_secret"
            self.assertTrue(secret_path.exists())
            self.assertEqual(len(secret_path.read_bytes()), 32)

    def test_api_without_token_uses_error_envelope(self):
        with tempfile.TemporaryDirectory() as tmp:
            with TestClient(create_app(test_settings(tmp))) as client:
                response = client.get("/api/auth/me")
                self.assertEqual(response.status_code, 401)
                self.assertEqual(
                    response.json(),
                    {
                        "error": {
                            "code": "unauthorized",
                            "message": "身份凭据无效或已过期。",
                        }
                    },
                )

    def test_api_404_and_405_use_error_envelope(self):
        with tempfile.TemporaryDirectory() as tmp:
            with TestClient(create_app(test_settings(tmp))) as client:
                registered = client.post(
                    "/api/auth/register",
                    json={
                        "email": "errors@example.com",
                        "password": "password123",
                    },
                ).json()
                headers = {
                    "Authorization": f"Bearer {registered['token']}",
                }
                missing = client.get("/api/nope", headers=headers)
                self.assertEqual(missing.status_code, 404)
                self.assertEqual(missing.json()["error"]["code"], "not_found")

                wrong_method = client.patch("/api/workspaces", headers=headers)
                self.assertEqual(wrong_method.status_code, 405)
                self.assertEqual(
                    wrong_method.json()["error"]["code"],
                    "method_not_allowed",
                )


if __name__ == "__main__":
    unittest.main()

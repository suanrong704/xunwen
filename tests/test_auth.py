import sys
import tempfile
import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.auth import resolve_jwt_secret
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


def register(client: TestClient, email: str, password: str = "password123"):
    return client.post(
        "/api/auth/register",
        json={"email": email, "password": password},
    )


class AuthTest(unittest.TestCase):
    def test_register_login_duplicate_and_me(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            with TestClient(create_app(settings)) as client:
                first = register(client, "a@example.com")
                self.assertEqual(first.status_code, 200)
                self.assertEqual(register(client, "a@example.com").status_code, 409)

                wrong = client.post(
                    "/api/auth/login",
                    json={"email": "a@example.com", "password": "wrong-password"},
                )
                self.assertEqual(wrong.status_code, 401)
                self.assertEqual(
                    wrong.json()["error"]["code"],
                    "invalid_credentials",
                )

                login = client.post(
                    "/api/auth/login",
                    json={"email": "a@example.com", "password": "password123"},
                )
                self.assertEqual(login.status_code, 200)
                token = login.json()["token"]
                payload = jwt.decode(token, options={"verify_signature": False})
                self.assertEqual(set(payload), {"sub", "tenant_id", "exp"})
                me = client.get(
                    "/api/auth/me",
                    headers={"Authorization": f"Bearer {token}"},
                )
                self.assertEqual(me.status_code, 200)
                self.assertEqual(me.json()["email"], "a@example.com")
                self.assertEqual(me.json()["role"], "owner")

            import sqlite3

            conn = sqlite3.connect(settings.db_path)
            try:
                tenant_name = conn.execute("SELECT name FROM tenants").fetchone()[0]
            finally:
                conn.close()
            self.assertEqual(tenant_name, "个人空间")

    def test_missing_forged_and_expired_tokens_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = make_settings(tmp)
            with TestClient(create_app(settings)) as client:
                registered = register(client, "b@example.com").json()
                user_id = registered["user_id"]
                tenant_id = registered["tenant_id"]
                secret = resolve_jwt_secret(settings)

                missing = client.get("/api/auth/me")
                self.assertEqual(missing.status_code, 401)

                forged = jwt.encode(
                    {
                        "sub": user_id,
                        "tenant_id": "some-other-tenant",
                        "exp": datetime.now(UTC) + timedelta(hours=1),
                    },
                    secret,
                    algorithm="HS256",
                )
                forged_response = client.get(
                    "/api/auth/me",
                    headers={"Authorization": f"Bearer {forged}"},
                )
                self.assertEqual(forged_response.status_code, 401)

                expired = jwt.encode(
                    {
                        "sub": user_id,
                        "tenant_id": tenant_id,
                        "exp": datetime.now(UTC) - timedelta(seconds=1),
                    },
                    secret,
                    algorithm="HS256",
                )
                expired_response = client.get(
                    "/api/auth/me",
                    headers={"Authorization": f"Bearer {expired}"},
                )
                self.assertEqual(expired_response.status_code, 401)

    def test_password_max_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            with TestClient(create_app(make_settings(tmp))) as client:
                response = register(client, "long@example.com", "x" * 129)
                self.assertEqual(response.status_code, 422)
                self.assertEqual(
                    response.json()["error"]["code"],
                    "validation_error",
                )


if __name__ == "__main__":
    unittest.main()

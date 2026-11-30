from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt

from backend.config import Settings
from backend.db import connect
from backend.errors import unauthorized


@dataclass(frozen=True)
class UserContext:
    user_id: str
    tenant_id: str
    email: str
    role: str


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace(
        "+00:00",
        "Z",
    )


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return "scrypt${}${}".format(
        base64.b64encode(salt).decode("ascii"),
        base64.b64encode(digest).decode("ascii"),
    )


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, encoded_salt, encoded_hash = stored.split("$", 2)
        if scheme != "scrypt":
            return False
        salt = base64.b64decode(encoded_salt)
        expected = base64.b64decode(encoded_hash)
    except (ValueError, TypeError):
        return False
    actual = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return hmac.compare_digest(actual, expected)


def resolve_jwt_secret(settings: Settings) -> bytes:
    if settings.jwt_secret:
        return settings.jwt_secret.encode("utf-8")
    path = settings.data_dir / ".jwt_secret"
    if path.exists():
        value = path.read_bytes()
        if len(value) != 32:
            raise RuntimeError("JWT secret file must contain exactly 32 bytes")
        return value
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    value = secrets.token_bytes(32)
    path.write_bytes(value)
    try:
        path.chmod(0o600)
    except OSError:
        pass
    return value


def issue_jwt(
    user_id: str,
    tenant_id: str,
    secret: bytes,
    ttl_hours: int,
) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": user_id,
            "tenant_id": tenant_id,
            "iat": now,
            "exp": now + timedelta(hours=ttl_hours),
        },
        secret,
        algorithm="HS256",
    )


def decode_jwt(token: str, secret: bytes) -> dict:
    return jwt.decode(
        token,
        secret,
        algorithms=["HS256"],
        options={"require": ["sub", "tenant_id", "exp"]},
    )


def authenticate_api_request(request, settings: Settings) -> UserContext:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise unauthorized()
    token = header[7:].strip()
    if not token:
        raise unauthorized()
    try:
        payload = decode_jwt(token, resolve_jwt_secret(settings))
    except jwt.PyJWTError:
        raise unauthorized() from None

    conn = connect(settings.db_path)
    try:
        row = conn.execute(
            """
            SELECT users.*, tenants.status AS tenant_status
            FROM users
            JOIN tenants ON tenants.id = users.tenant_id
            WHERE users.id = ?
            """,
            (payload["sub"],),
        ).fetchone()
    finally:
        conn.close()
    if row is None or row["tenant_status"] != "active":
        raise unauthorized()
    if not hmac.compare_digest(
        str(payload["tenant_id"]),
        str(row["tenant_id"]),
    ):
        raise unauthorized()
    return UserContext(
        user_id=row["id"],
        tenant_id=row["tenant_id"],
        email=row["email"],
        role=row["role"],
    )

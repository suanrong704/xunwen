from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Request

from backend.auth import (
    UserContext,
    hash_password,
    issue_jwt,
    utc_now,
    verify_password,
)
from backend.dependencies import AppContext, get_context, get_current_user, get_db
from backend.errors import ApiError, invalid_credentials
from backend.models import AuthResponse, Credentials, MeResponse
from backend.services.ids import new_id

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _normalized_email(email: object) -> str:
    return str(email).strip().casefold()


@router.post("/register", response_model=AuthResponse)
def register(
    body: Credentials,
    context: AppContext = Depends(get_context),
    conn=Depends(get_db),
) -> AuthResponse:
    email = _normalized_email(body.email)
    tenant_id = new_id()
    user_id = new_id()
    created_at = utc_now()
    try:
        with conn:
            conn.execute(
                """
                INSERT INTO tenants(id, name, plan, status, created_at)
                VALUES (?, '个人空间', 'free', 'active', ?)
                """,
                (tenant_id, created_at),
            )
            conn.execute(
                """
                INSERT INTO users(id, tenant_id, email, password_hash, role, created_at)
                VALUES (?, ?, ?, ?, 'owner', ?)
                """,
                (
                    user_id,
                    tenant_id,
                    email,
                    hash_password(body.password),
                    created_at,
                ),
            )
    except sqlite3.IntegrityError:
        raise ApiError(409, "email_exists", "该邮箱已注册。") from None
    token = issue_jwt(
        user_id,
        tenant_id,
        context.jwt_secret,
        context.settings.jwt_ttl_hours,
    )
    return AuthResponse(token=token, tenant_id=tenant_id, user_id=user_id)


@router.post("/login", response_model=AuthResponse)
def login(
    body: Credentials,
    context: AppContext = Depends(get_context),
    conn=Depends(get_db),
) -> AuthResponse:
    email = _normalized_email(body.email)
    row = conn.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,),
    ).fetchone()
    if row is None or not verify_password(body.password, row["password_hash"]):
        raise invalid_credentials()
    token = issue_jwt(
        row["id"],
        row["tenant_id"],
        context.jwt_secret,
        context.settings.jwt_ttl_hours,
    )
    return AuthResponse(
        token=token,
        tenant_id=row["tenant_id"],
        user_id=row["id"],
    )


@router.get("/me", response_model=MeResponse)
def me(user: UserContext = Depends(get_current_user)) -> MeResponse:
    return MeResponse(
        user_id=user.user_id,
        tenant_id=user.tenant_id,
        email=user.email,
        role=user.role,
    )

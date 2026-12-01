from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from fastapi import Request

from backend.auth import UserContext
from backend.config import Settings
from backend.db import connect


@dataclass(frozen=True)
class AppContext:
    settings: Settings
    jwt_secret: bytes


def get_context(request: Request) -> AppContext:
    return request.app.state.context


def get_db(request: Request) -> Iterator:
    conn = connect(request.app.state.context.settings.db_path)
    try:
        yield conn
    finally:
        conn.close()


def get_current_user(request: Request) -> UserContext:
    return request.state.current_user

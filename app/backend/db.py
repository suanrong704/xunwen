from __future__ import annotations

import sqlite3
from pathlib import Path

from backend.config import SQLITE_BUSY_TIMEOUT_MS

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


def connect(db_path: Path) -> sqlite3.Connection:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute(f"PRAGMA busy_timeout={int(SQLITE_BUSY_TIMEOUT_MS)}")
    return conn


def migrate(
    db_path: Path,
    migrations_dir: Path = MIGRATIONS_DIR,
) -> int:
    db_path = Path(db_path)
    migrations_dir = Path(migrations_dir)
    conn = connect(db_path)
    try:
        current = conn.execute("PRAGMA user_version").fetchone()[0]
        for path in sorted(migrations_dir.glob("[0-9][0-9][0-9]_*.sql")):
            version = int(path.name[:3])
            if version <= current:
                continue
            sql = path.read_text(encoding="utf-8")
            try:
                conn.executescript(
                    "BEGIN IMMEDIATE;\n"
                    f"{sql}\n"
                    f"PRAGMA user_version={version};\n"
                    "COMMIT;"
                )
            except Exception:
                conn.rollback()
                raise
            current = version
        return current
    finally:
        conn.close()

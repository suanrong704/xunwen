from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.version import VERSION

PROJECT_ROOT = Path(__file__).resolve().parents[2]
APP_WEB_DIR = PROJECT_ROOT / "app" / "web"
VENDOR_DIR = PROJECT_ROOT / "web" / "vendor"
I18N_DIR = PROJECT_ROOT / "web" / "i18n"


def register_static_routes(app: FastAPI) -> None:
    app.mount("/static", StaticFiles(directory=APP_WEB_DIR), name="static")
    app.mount("/vendor", StaticFiles(directory=VENDOR_DIR), name="vendor")
    app.mount("/i18n", StaticFiles(directory=I18N_DIR), name="i18n")

    @app.get("/health", include_in_schema=False)
    def health() -> dict[str, str]:
        return {"status": "ok", "version": VERSION}

    @app.get("/", include_in_schema=False)
    def home() -> FileResponse:
        return FileResponse(APP_WEB_DIR / "index.html")

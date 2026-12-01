from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.auth import authenticate_api_request, resolve_jwt_secret
from backend.config import Settings
from backend.db import migrate
from backend.dependencies import AppContext
from backend.errors import ApiError, error_response, unauthorized
from backend.routers import auth, documents, evidence, jobs, workspaces
from backend.services.jobs import recover_interrupted_jobs
from backend.services.parse_queue import ParseQueue, process_document_job
from backend.static_routes import register_static_routes

PUBLIC_API_PATHS = {
    "/api/auth/register",
    "/api/auth/login",
}


def _is_public_api_path(path: str) -> bool:
    return (
        path in PUBLIC_API_PATHS
        or path.startswith("/api/public/")
        or path.startswith("/api/v1/chat/completions")
    )


def create_app(
    settings: Settings | None = None,
    parse_runner=None,
) -> FastAPI:
    app_settings = settings or Settings.load()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app_settings.data_dir.mkdir(parents=True, exist_ok=True)
        migrate(app_settings.db_path)
        app.state.context = AppContext(
            settings=app_settings,
            jwt_secret=resolve_jwt_secret(app_settings),
        )
        recover_interrupted_jobs(app_settings.db_path)
        app.state.parse_queue = ParseQueue(
            app_settings,
            parse_runner or process_document_job,
        )
        app.state.parse_queue.start()
        yield
        app.state.parse_queue.stop()

    app = FastAPI(title="循文", lifespan=lifespan)

    @app.exception_handler(ApiError)
    async def handle_api_error(_request: Request, exc: ApiError):
        return error_response(exc)

    @app.exception_handler(RequestValidationError)
    async def handle_validation(_request: Request, _exc: RequestValidationError):
        return error_response(
            ApiError(422, "validation_error", "请求参数不合法。")
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(_request: Request, exc: StarletteHTTPException):
        if exc.status_code == 404:
            return error_response(ApiError(404, "not_found", "资源不存在。"))
        if exc.status_code == 405:
            return error_response(
                ApiError(405, "method_not_allowed", "请求方法不受支持。")
            )
        return error_response(
            ApiError(exc.status_code, "http_error", str(exc.detail))
        )

    @app.middleware("http")
    async def jwt_guard(request: Request, call_next):
        path = request.url.path
        if (
            not path.startswith("/api/")
            or _is_public_api_path(path)
            or request.method == "OPTIONS"
        ):
            return await call_next(request)
        try:
            request.state.current_user = authenticate_api_request(
                request,
                app.state.context.settings,
                app.state.context.jwt_secret,
            )
        except ApiError:
            return error_response(unauthorized())
        return await call_next(request)

    register_static_routes(app)
    app.include_router(auth.router)
    app.include_router(documents.router)
    app.include_router(evidence.router)
    app.include_router(jobs.router)
    app.include_router(workspaces.router)
    return app

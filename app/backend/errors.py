from __future__ import annotations

from dataclasses import dataclass

from fastapi.responses import JSONResponse


@dataclass
class ApiError(Exception):
    status_code: int
    code: str
    message: str


def error_response(error: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=error.status_code,
        content={
            "error": {
                "code": error.code,
                "message": error.message,
            }
        },
    )


def unauthorized() -> ApiError:
    return ApiError(401, "unauthorized", "身份凭据无效或已过期。")


def invalid_credentials() -> ApiError:
    return ApiError(401, "invalid_credentials", "邮箱或密码错误。")


def validation_error(message: str = "请求参数不合法。") -> ApiError:
    return ApiError(422, "validation_error", message)

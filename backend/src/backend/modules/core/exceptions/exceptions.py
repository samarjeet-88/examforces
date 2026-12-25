from typing import Any

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.modules.core.response import ErrorDetail, ErrorResponse

log = structlog.get_logger("backend.exceptions")


class AppError(Exception):
    code: str = "internal_error"
    http_status: int = 500

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        http_status: int | None = None,
        details: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if http_status is not None:
            self.http_status = http_status
        self.details = details


class NotFoundError(AppError):
    code = "not_found"
    http_status = 404


class UnauthorizedError(AppError):
    code = "unauthorized"
    http_status = 401


class ForbiddenError(AppError):
    code = "forbidden"
    http_status = 403


class DuplicateError(AppError):
    code = "duplicate"
    http_status = 409


class ValidationFailedError(AppError):
    code = "validation_failed"
    http_status = 422


class InvalidReferenceError(AppError):
    code = "invalid_reference"
    http_status = 400


class ConstraintError(AppError):
    code = "constraint_violation"
    http_status = 400


class QueryTimeoutError(AppError):
    code = "query_timeout"
    http_status = 504


class DatabaseUnavailableError(AppError):
    code = "database_unavailable"
    http_status = 503


def _get_request_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None)


def _error_json_response(
    *,
    status_code: int,
    code: str,
    message: str,
    request_id: str | None,
    details: Any | None = None,
) -> JSONResponse:
    payload = ErrorResponse(
        error=ErrorDetail(code=code, message=message, details=details),
        request_id=request_id,
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump(mode="json"))


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        log.warning(
            "app_error",
            code=exc.code,
            http_status=exc.http_status,
            message=exc.message,
        )
        return _error_json_response(
            status_code=exc.http_status,
            code=exc.code,
            message=exc.message,
            request_id=_get_request_id(request),
            details=exc.details,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        sanitized_errors = [
            {
                "loc": list(error.get("loc", ())),
                "msg": error.get("msg", "Invalid value"),
                "type": error.get("type", "value_error"),
            }
            for error in exc.errors()
        ]
        log.info("request_validation_failed", error_count=len(sanitized_errors))
        return _error_json_response(
            status_code=422,
            code="validation_failed",
            message="Request validation failed.",
            request_id=_get_request_id(request),
            details=sanitized_errors,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        log.exception("unhandled_exception", exc_type=type(exc).__name__)
        return _error_json_response(
            status_code=500,
            code="internal_error",
            message="An unexpected error occurred.",
            request_id=_get_request_id(request),
        )

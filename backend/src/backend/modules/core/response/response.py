from http import HTTPStatus
from typing import Any, Literal

from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


class BaseResponse[T](BaseModel):
    success: bool
    message: str
    data: T | None = None

    @classmethod
    def ok(cls, data: T | None = None, message: str = "ok") -> BaseResponse[T]:
        return cls(success=True, message=message, data=data)

    @classmethod
    def fail(cls, message: str = "error", data: T | None = None) -> BaseResponse[T]:
        return cls(success=False, message=message, data=data)


class PaginationMeta(BaseModel):
    total: int = Field(ge=0)
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)
    has_more: bool


class PaginatedResponse[T](BaseModel):
    success: bool = True
    message: str = "ok"
    items: list[T]
    meta: PaginationMeta

    @classmethod
    def create(
        cls,
        items: list[T],
        *,
        total: int,
        limit: int,
        offset: int,
        message: str = "ok",
    ) -> PaginatedResponse[T]:
        has_more = (offset + len(items)) < total
        return cls(
            success=True,
            message=message,
            items=items,
            meta=PaginationMeta(
                total=total,
                limit=limit,
                offset=offset,
                has_more=has_more,
            ),
        )


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ErrorResponse(BaseModel):
    success: Literal[False] = False
    error: ErrorDetail
    request_id: str | None = None


class ApiResponse:
    @staticmethod
    def send(
        status_code: int,
        data: Any = None,
        message: str | None = None,
    ) -> JSONResponse:
        success = status_code < 400
        resolved_message = message if message is not None else HTTPStatus(status_code).phrase
        payload = BaseResponse(success=success, message=resolved_message, data=data)
        return JSONResponse(status_code=status_code, content=payload.model_dump(mode="json"))

    @classmethod
    def ok(cls, data: Any = None, message: str = "OK") -> JSONResponse:
        return cls.send(200, data=data, message=message)

    @classmethod
    def created(cls, data: Any = None, message: str = "Created") -> JSONResponse:
        return cls.send(201, data=data, message=message)

    @classmethod
    def bad_request(cls, message: str = "Bad Request", data: Any = None) -> JSONResponse:
        return cls.send(400, data=data, message=message)

    @classmethod
    def unauthorized(cls, message: str = "Unauthorized", data: Any = None) -> JSONResponse:
        return cls.send(401, data=data, message=message)

    @classmethod
    def forbidden(cls, message: str = "Forbidden", data: Any = None) -> JSONResponse:
        return cls.send(403, data=data, message=message)

    @classmethod
    def not_found(cls, message: str = "Not Found", data: Any = None) -> JSONResponse:
        return cls.send(404, data=data, message=message)

    @classmethod
    def conflict(cls, message: str = "Conflict", data: Any = None) -> JSONResponse:
        return cls.send(409, data=data, message=message)

    @classmethod
    def server_error(
        cls,
        message: str = "Internal Server Error",
        data: Any = None,
    ) -> JSONResponse:
        return cls.send(500, data=data, message=message)

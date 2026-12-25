from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.modules.core.exceptions import (
    ConstraintError,
    DatabaseUnavailableError,
    DuplicateError,
    InvalidReferenceError,
    NotFoundError,
    QueryTimeoutError,
    ValidationFailedError,
    register_exception_handlers,
)
from backend.modules.core.logging import REQUEST_ID_HEADER, RequestIdMiddleware


def _build_test_app() -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestIdMiddleware)
    register_exception_handlers(app)

    @app.get("/app-error")
    async def raise_app_error() -> None:
        raise DuplicateError("Duplicate row", details={"field": "email"})

    @app.get("/validation/{item_id}")
    async def validate_item(item_id: int) -> dict[str, int]:
        return {"item_id": item_id}

    @app.get("/crash")
    async def crash() -> None:
        raise RuntimeError("secret internal failure")

    return app


def test_exception_subclass_defaults() -> None:
    assert NotFoundError("x").http_status == 404
    assert DuplicateError("x").http_status == 409
    assert ValidationFailedError("x").http_status == 422
    assert InvalidReferenceError("x").http_status == 400
    assert ConstraintError("x").http_status == 400
    assert QueryTimeoutError("x").http_status == 504
    assert DatabaseUnavailableError("x").http_status == 503


def test_app_error_handler_returns_standard_error_response() -> None:
    client = TestClient(_build_test_app(), raise_server_exceptions=False)
    resp = client.get("/app-error", headers={REQUEST_ID_HEADER: "req-abc"})

    assert resp.status_code == 409
    assert resp.headers[REQUEST_ID_HEADER] == "req-abc"
    body = resp.json()
    assert body["success"] is False
    assert body["error"]["code"] == "duplicate"
    assert body["error"]["message"] == "Duplicate row"
    assert body["error"]["details"] == {"field": "email"}
    assert body["request_id"] == "req-abc"


def test_validation_error_handler_returns_422_envelope() -> None:
    client = TestClient(_build_test_app(), raise_server_exceptions=False)
    resp = client.get("/validation/not-an-int")

    assert resp.status_code == 422
    body = resp.json()
    assert body["success"] is False
    assert body["error"]["code"] == "validation_failed"
    assert isinstance(body["error"]["details"], list)
    assert body["request_id"]


def test_unexpected_exception_hides_traceback() -> None:
    client = TestClient(_build_test_app(), raise_server_exceptions=False)
    resp = client.get("/crash")

    assert resp.status_code == 500
    body = resp.json()
    assert body["success"] is False
    assert body["error"]["code"] == "internal_error"
    assert "secret internal failure" not in body["error"]["message"]
    assert "Traceback" not in resp.text

from typing import cast

import structlog
from fastapi import FastAPI
from fastapi.testclient import TestClient
from structlog.types import WrappedLogger

from backend.modules.core.logging import (
    REDACTED_VALUE,
    REQUEST_ID_HEADER,
    BaseLogger,
    RequestIdMiddleware,
    redact_sensitive_fields,
)


def test_redaction_processor_masks_nested_keys() -> None:
    event = {
        "event": "login_attempt",
        "password": "super-secret-password",
        "headers": {
            "Authorization": "Bearer abc",
            "user-agent": "pytest",
        },
        "items": [
            {"api_key": "k-123", "ok": True},
        ],
    }
    redacted = redact_sensitive_fields(cast(WrappedLogger, None), "info", event)

    assert redacted["password"] == REDACTED_VALUE
    assert redacted["headers"]["Authorization"] == REDACTED_VALUE
    assert redacted["headers"]["user-agent"] == "pytest"
    assert redacted["items"][0]["api_key"] == REDACTED_VALUE
    assert redacted["items"][0]["ok"] is True


def test_base_logger_binds_class_name() -> None:

    class DummyService(BaseLogger):
        pass

    svc = DummyService()
    assert svc.log is svc.log
    assert svc.log._context["component"] == "DummyService"


def test_request_id_middleware_echoes_and_clears_context() -> None:
    app = FastAPI()
    app.add_middleware(RequestIdMiddleware)

    @app.get("/ping")
    async def ping() -> dict[str, str]:
        return {"request_id": structlog.contextvars.get_contextvars().get("request_id", "")}

    client = TestClient(app)

    resp_custom = client.get("/ping", headers={REQUEST_ID_HEADER: "custom-id-1"})
    assert resp_custom.headers[REQUEST_ID_HEADER] == "custom-id-1"
    assert resp_custom.json()["request_id"] == "custom-id-1"
    assert structlog.contextvars.get_contextvars() == {}

    resp_generated = client.get("/ping")
    generated_id = resp_generated.headers[REQUEST_ID_HEADER]
    assert generated_id
    assert resp_generated.json()["request_id"] == generated_id
    assert structlog.contextvars.get_contextvars() == {}

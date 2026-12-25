import json

from backend.modules.core.response import (
    ApiResponse,
    BaseResponse,
    ErrorDetail,
    ErrorResponse,
    PaginatedResponse,
)


def test_base_response_ok_and_fail() -> None:
    ok_resp = BaseResponse.ok(data={"id": 1}, message="created")
    assert ok_resp.success is True
    assert ok_resp.message == "created"
    assert ok_resp.data == {"id": 1}

    fail_resp = BaseResponse.fail(message="boom", data={"reason": "db"})
    assert fail_resp.success is False
    assert fail_resp.message == "boom"
    assert fail_resp.data == {"reason": "db"}


def test_paginated_response_has_more() -> None:
    first_page = PaginatedResponse.create(items=[1, 2], total=5, limit=2, offset=0)
    assert first_page.meta.has_more is True
    assert first_page.meta.total == 5

    last_page = PaginatedResponse.create(items=[5], total=5, limit=2, offset=4)
    assert last_page.meta.has_more is False


def test_error_response_shape() -> None:
    err = ErrorResponse(
        error=ErrorDetail(code="duplicate", message="Already exists", details={"id": 7}),
        request_id="req-123",
    )
    payload = err.model_dump()
    assert payload == {
        "success": False,
        "error": {"code": "duplicate", "message": "Already exists", "details": {"id": 7}},
        "request_id": "req-123",
    }


def test_api_response_status_helpers() -> None:
    ok = ApiResponse.send(200, data={"id": 1})
    assert ok.status_code == 200
    assert json.loads(bytes(ok.body)) == {"success": True, "message": "OK", "data": {"id": 1}}

    unauth = ApiResponse.unauthorized("Invalid token")
    assert unauth.status_code == 401
    assert json.loads(bytes(unauth.body)) == {
        "success": False,
        "message": "Invalid token",
        "data": None,
    }

    created = ApiResponse.created(data={"id": 2})
    assert created.status_code == 201
    assert json.loads(bytes(created.body)) == {
        "success": True,
        "message": "Created",
        "data": {"id": 2},
    }

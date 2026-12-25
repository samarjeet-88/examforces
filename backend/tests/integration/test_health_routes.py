from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.modules.core.config import Settings
from backend.modules.core.database import Database, get_database
from backend.modules.core.redis import RedisClient, get_redis


@pytest.mark.integration
def test_health_endpoint_returns_200(integration_settings: Settings) -> None:
    app = create_app(integration_settings)
    with TestClient(app) as client:
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["status"] == "healthy"
        assert body["data"]["database"]["ok"] is True
        assert "size" in body["data"]["database"]
        assert body["data"]["redis"]["ok"] is True


def test_health_returns_503_when_redis_down(integration_settings: Settings) -> None:
    app = create_app(integration_settings)

    fake_db = AsyncMock(spec=Database)
    fake_db.health.return_value = {"ok": True, "size": 1, "available": 1, "waiting": 0}
    fake_redis = AsyncMock(spec=RedisClient)
    fake_redis.ping.return_value = False

    app.dependency_overrides[get_database] = lambda: fake_db
    app.dependency_overrides[get_redis] = lambda: fake_redis

    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 503
    body = resp.json()
    assert body["success"] is False
    assert body["data"]["status"] == "unhealthy"
    assert body["data"]["database"]["ok"] is True
    assert body["data"]["redis"]["ok"] is False

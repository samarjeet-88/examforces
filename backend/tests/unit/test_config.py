import pytest
from pydantic import ValidationError

from backend.modules.core.config import Settings, get_settings


def test_settings_defaults() -> None:
    settings = Settings(_env_file=None)
    assert settings.app_env == "local"
    assert settings.db_pool_min_size <= settings.db_pool_max_size
    assert settings.db_statement_timeout_ms > 0
    assert settings.redis_max_connections >= 1
    assert settings.log_level == "INFO"
    assert settings.log_json is False


def test_settings_env_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DB_POOL_MIN_SIZE", "4")
    monkeypatch.setenv("DB_POOL_MAX_SIZE", "16")
    monkeypatch.setenv("LOG_LEVEL", "debug")
    monkeypatch.setenv("LOG_JSON", "true")

    settings = Settings(_env_file=None)
    assert settings.app_env == "production"
    assert settings.db_pool_min_size == 4
    assert settings.db_pool_max_size == 16
    assert settings.log_level == "DEBUG"
    assert settings.log_json is True


def test_settings_rejects_min_gt_max_pool_size() -> None:
    with pytest.raises(ValidationError, match="db_pool_min_size"):
        Settings(_env_file=None, db_pool_min_size=10, db_pool_max_size=2)


@pytest.mark.parametrize(
    "field_name,value",
    [
        ("db_pool_acquire_timeout_sec", 0),
        ("db_pool_max_lifetime_sec", -1),
        ("db_statement_timeout_ms", 0),
        ("db_idle_in_transaction_timeout_ms", -100),
        ("redis_socket_timeout_sec", 0),
        ("redis_connect_timeout_sec", -5),
        ("db_keepalives_idle_sec", 0),
        ("db_keepalives_interval_sec", 0),
        ("db_keepalives_count", 0),
    ],
)
def test_settings_rejects_non_positive_timeouts(field_name: str, value: int) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **{field_name: value})


def test_settings_rejects_invalid_urls() -> None:
    with pytest.raises(ValidationError, match="DATABASE_URL"):
        Settings(_env_file=None, database_url="mysql://localhost/db")
    with pytest.raises(ValidationError, match="REDIS_URL"):
        Settings(_env_file=None, redis_url="http://localhost:6379")


def test_get_settings_is_cached_singleton() -> None:
    first = get_settings()
    second = get_settings()
    assert first is second

import pytest

from backend.modules.core.config import Settings


@pytest.fixture
def integration_settings() -> Settings:
    return Settings(
        _env_file=None,
        app_env="test",
        db_pool_min_size=1,
        db_pool_max_size=4,
        db_statement_timeout_ms=1000,
        db_idle_in_transaction_timeout_ms=5000,
        db_application_name="examforces-integration-test",
    )

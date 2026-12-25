from collections.abc import Iterator

import pytest

from backend.modules.core.config import get_settings
from backend.modules.core.database import Database
from backend.modules.core.redis import RedisClient


@pytest.fixture(autouse=True)
def _reset_singletons() -> Iterator[None]:
    get_settings.cache_clear()
    Database.reset_instance()
    RedisClient.reset_instance()
    yield
    get_settings.cache_clear()
    Database.reset_instance()
    RedisClient.reset_instance()

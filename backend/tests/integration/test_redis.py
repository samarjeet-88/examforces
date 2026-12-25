import asyncio

import pytest

from backend.modules.core.config import Settings
from backend.modules.core.redis import RedisClient


@pytest.mark.integration
def test_redis_ping_and_roundtrip(integration_settings: Settings) -> None:

    async def _run() -> None:
        redis_client = RedisClient(integration_settings)
        try:
            assert await redis_client.ping() is True
            client = redis_client.get_client()
            key = "examforces:integration:test_key"
            await client.set(key, "hello", ex=10)
            assert await client.get(key) == "hello"
            await client.delete(key)
        finally:
            await redis_client.close()

    asyncio.run(_run())

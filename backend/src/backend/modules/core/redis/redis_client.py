import threading

import redis.asyncio as aioredis
from redis.exceptions import RedisError

from backend.modules.core.config import Settings, get_settings
from backend.modules.core.logging import BaseLogger


class RedisClient(BaseLogger):
    _instance: RedisClient | None = None
    _lock: threading.Lock = threading.Lock()
    _initialized: bool = False

    def __new__(cls, settings: Settings | None = None) -> RedisClient:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, settings: Settings | None = None) -> None:
        if self._initialized:
            return
        self._settings = settings or get_settings()
        self._pool: aioredis.ConnectionPool = aioredis.ConnectionPool.from_url(
            self._settings.redis_url,
            max_connections=self._settings.redis_max_connections,
            socket_timeout=self._settings.redis_socket_timeout_sec,
            socket_connect_timeout=self._settings.redis_connect_timeout_sec,
            health_check_interval=self._settings.redis_health_check_interval_sec,
            decode_responses=self._settings.redis_decode_responses,
        )
        self._client: aioredis.Redis = aioredis.Redis(connection_pool=self._pool)
        self._initialized = True

    def get_client(self) -> aioredis.Redis:
        return self._client

    async def ping(self) -> bool:
        try:
            return bool(await self._client.ping())
        except (RedisError, OSError) as exc:
            self.log.warning("redis_ping_failed", error=str(exc))
            return False

    async def close(self) -> None:
        await self._client.aclose()
        await self._pool.disconnect()
        self.log.info("redis_pool_closed")

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None


def get_redis() -> RedisClient:
    return RedisClient()

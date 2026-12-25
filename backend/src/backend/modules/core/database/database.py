import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import psycopg
from pgvector.psycopg import register_vector_async
from psycopg import AsyncConnection
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool, PoolTimeout

from backend.modules.core.config import Settings, get_settings
from backend.modules.core.exceptions import DatabaseUnavailableError
from backend.modules.core.logging import BaseLogger


class Database(BaseLogger):
    _instance: Database | None = None
    _lock: threading.Lock = threading.Lock()
    _initialized: bool = False

    def __new__(cls, settings: Settings | None = None) -> Database:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, settings: Settings | None = None) -> None:
        if self._initialized:
            return
        self._settings = settings or get_settings()
        self._pool = AsyncConnectionPool(
            conninfo=self._settings.database_url,
            kwargs={
                "connect_timeout": self._settings.db_connect_timeout_sec,
                "keepalives": int(self._settings.db_keepalives),
                "keepalives_idle": self._settings.db_keepalives_idle_sec,
                "keepalives_interval": self._settings.db_keepalives_interval_sec,
                "keepalives_count": self._settings.db_keepalives_count,
                "row_factory": dict_row,
            },
            min_size=self._settings.db_pool_min_size,
            max_size=self._settings.db_pool_max_size,
            max_lifetime=self._settings.db_pool_max_lifetime_sec,
            max_idle=self._settings.db_pool_max_idle_sec,
            timeout=self._settings.db_pool_acquire_timeout_sec,
            reconnect_timeout=self._settings.db_pool_reconnect_timeout_sec,
            name=self._settings.db_application_name,
            open=False,
            configure=self._configure_connection,
            check=AsyncConnectionPool.check_connection,
        )
        self._is_open = False
        self._initialized = True

    @property
    def settings(self) -> Settings:
        return self._settings

    async def _configure_connection(self, conn: AsyncConnection[dict[str, Any]]) -> None:
        conn.row_factory = dict_row
        async with conn.cursor() as cur:
            await cur.execute(
                """
                SELECT
                    set_config('statement_timeout', %s, false),
                    set_config('idle_in_transaction_session_timeout', %s, false),
                    set_config('application_name', %s, false),
                    set_config('TimeZone', 'UTC', false)
                """,
                (
                    f"{self._settings.db_statement_timeout_ms}ms",
                    f"{self._settings.db_idle_in_transaction_timeout_ms}ms",
                    self._settings.db_application_name,
                ),
            )
        await register_vector_async(conn)
        await conn.commit()

    async def open(self) -> None:
        if self._is_open:
            return
        try:
            await self._pool.open()
            await self._pool.wait(timeout=self._settings.db_pool_acquire_timeout_sec)
        except (PoolTimeout, psycopg.Error, OSError) as exc:
            self.log.error(
                "db_pool_open_failed",
                timeout_sec=self._settings.db_pool_acquire_timeout_sec,
                error=str(exc),
            )
            try:
                await self._pool.close()
            except Exception:
                self.log.debug("db_pool_cleanup_after_failed_open")
            raise DatabaseUnavailableError("Failed to connect to the database on startup.") from exc

        self._is_open = True
        self.log.info(
            "db_pool_opened",
            min_size=self._settings.db_pool_min_size,
            max_size=self._settings.db_pool_max_size,
            pool_name=self._settings.db_application_name,
        )

    async def close(self) -> None:
        if not self._is_open:
            return
        await self._pool.close()
        self._is_open = False
        self.log.info("db_pool_closed", pool_name=self._settings.db_application_name)

    @asynccontextmanager
    async def connection(self) -> AsyncIterator[AsyncConnection[dict[str, Any]]]:
        if not self._is_open:
            raise DatabaseUnavailableError("Database connection pool is not open.")
        try:
            async with self._pool.connection() as conn:
                yield conn
        except PoolTimeout as exc:
            self.log.warning(
                "db_pool_acquire_timeout",
                timeout_sec=self._settings.db_pool_acquire_timeout_sec,
            )
            raise DatabaseUnavailableError("Timed out acquiring a database connection.") from exc

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[AsyncConnection[dict[str, Any]]]:
        async with self.connection() as conn, conn.transaction():
            yield conn

    async def ping(self) -> bool:
        try:
            async with self.connection() as conn, conn.cursor() as cur:
                await cur.execute("SELECT 1")
                row = await cur.fetchone()
                return row is not None
        except Exception as exc:
            self.log.warning("db_ping_failed", error=str(exc))
            return False

    async def health(self) -> dict[str, Any]:
        ok = await self.ping()
        stats = self._pool.get_stats()
        size = int(stats.get("pool_size", 0))
        available = int(stats.get("pool_available", 0))
        waiting = int(stats.get("requests_waiting", 0))
        in_use = max(size - available, 0)
        usage_ratio = (
            round(in_use / self._settings.db_pool_max_size, 3)
            if self._settings.db_pool_max_size > 0
            else 0.0
        )
        return {
            "ok": ok,
            "size": size,
            "available": available,
            "waiting": waiting,
            "min_size": self._settings.db_pool_min_size,
            "max_size": self._settings.db_pool_max_size,
            "usage_ratio": usage_ratio,
        }

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None


def get_database() -> Database:
    return Database()

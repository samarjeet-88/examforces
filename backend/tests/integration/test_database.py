import asyncio

import pytest

from backend.modules.core.config import Settings
from backend.modules.core.database import BaseRepository, Database
from backend.modules.core.exceptions import QueryTimeoutError


@pytest.mark.integration
def test_pool_configure_callbacks_and_health(integration_settings: Settings) -> None:

    async def _run() -> None:
        db = Database(integration_settings)
        await db.open()
        try:
            assert await db.ping() is True
            health = await db.health()
            assert health["ok"] is True
            assert health["size"] >= 1
            assert "available" in health
            assert "waiting" in health
            assert "usage_ratio" in health

            async with db.connection() as conn, conn.cursor() as cur:
                await cur.execute(
                    """
                    SELECT
                        current_setting('statement_timeout') AS statement_timeout,
                        current_setting('idle_in_transaction_session_timeout') AS idle_tx_timeout,
                        current_setting('application_name') AS app_name,
                        current_setting('TimeZone') AS tz
                    """
                )
                row = await cur.fetchone()
                assert row is not None
                assert row["statement_timeout"] == "1s"
                assert row["idle_tx_timeout"] == "5s"
                assert row["app_name"] == "examforces-integration-test"
                assert row["tz"] == "UTC"
        finally:
            await db.close()

    asyncio.run(_run())


@pytest.mark.integration
def test_statement_timeout_raises_query_timeout_error(integration_settings: Settings) -> None:

    async def _run() -> None:
        db = Database(integration_settings)
        await db.open()
        repo = BaseRepository(db)
        try:
            with pytest.raises(QueryTimeoutError):
                await repo.run("SELECT pg_sleep(5)", fetch="value")
        finally:
            await db.close()

    asyncio.run(_run())


@pytest.mark.integration
def test_transaction_rolls_back_on_error(integration_settings: Settings) -> None:

    async def _run() -> None:
        db = Database(integration_settings)
        await db.open()
        repo = BaseRepository(db)
        try:
            async with db.connection() as conn:
                await repo.run(
                    "CREATE TEMP TABLE tx_test (id INT PRIMARY KEY, label TEXT)",
                    conn=conn,
                )
                await conn.commit()

                with pytest.raises(RuntimeError, match="force rollback"):
                    async with conn.transaction():
                        await repo.run(
                            "INSERT INTO tx_test (id, label) VALUES (%s, %s)",
                            (1, "rolled_back"),
                            conn=conn,
                        )
                        raise RuntimeError("force rollback")

                count = await repo.run("SELECT COUNT(*) FROM tx_test", fetch="value", conn=conn)
                assert count == 0
        finally:
            await db.close()

    asyncio.run(_run())

import asyncio

import pytest
from pydantic import BaseModel

from backend.modules.core.config import Settings
from backend.modules.core.database import BaseRepository, Database
from backend.modules.core.exceptions import DuplicateError


class TempItem(BaseModel):
    id: int
    code: str
    label: str


@pytest.mark.integration
def test_base_repository_run_and_duplicate(
    integration_settings: Settings,
) -> None:
    async def _run() -> None:
        db = Database(integration_settings)
        await db.open()
        repo = BaseRepository(db)
        try:
            async with db.connection() as conn:
                await repo.run(
                    """
                    CREATE TEMP TABLE repo_items (
                        id SERIAL PRIMARY KEY,
                        code TEXT UNIQUE NOT NULL,
                        label TEXT NOT NULL
                    )
                    """,
                    conn=conn,
                )

                created = await repo.run(
                    "INSERT INTO repo_items (code, label) VALUES (%s, %s) RETURNING id, code, label",
                    ("A1", "Alpha"),
                    fetch="one",
                    model=TempItem,
                    conn=conn,
                )
                assert isinstance(created, TempItem)
                assert created.code == "A1"

                await repo.run(
                    "INSERT INTO repo_items (code, label) VALUES (%s, %s)",
                    [("B2", "Beta"), ("C3", "Gamma"), ("D4", "Delta")],
                    many=True,
                    conn=conn,
                )

                one = await repo.run(
                    "SELECT id, code, label FROM repo_items WHERE code = %s",
                    ("B2",),
                    fetch="one",
                    model=TempItem,
                    conn=conn,
                )
                assert isinstance(one, TempItem) and one.label == "Beta"

                total = await repo.run(
                    "SELECT COUNT(*) FROM repo_items",
                    fetch="value",
                    conn=conn,
                )
                assert total == 4

                items = await repo.run(
                    "SELECT id, code, label FROM repo_items ORDER BY id",
                    model=TempItem,
                    conn=conn,
                )
                assert len(items) == 4
                assert isinstance(items[1], TempItem)
                assert items[1].code == "B2"

                with pytest.raises(DuplicateError):
                    async with conn.transaction():
                        await repo.run(
                            "INSERT INTO repo_items (code, label) VALUES (%s, %s)",
                            ("A1", "Duplicate Alpha"),
                            conn=conn,
                        )
        finally:
            await db.close()

    asyncio.run(_run())

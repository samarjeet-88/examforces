from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.core.database import BaseRepository


class BookmarkRepository(BaseRepository):
    async def question_exists(
        self,
        question_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> bool:
        found = await self.run(
            "SELECT 1 FROM questions WHERE id = %s",
            (question_id,),
            fetch="value",
            conn=conn,
            query_name="bookmark_question_exists",
        )
        return found is not None

    async def add_bookmark(
        self,
        *,
        user_id: UUID,
        question_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> None:
        await self.run(
            """
            INSERT INTO bookmarks (user_id, question_id)
            VALUES (%s, %s)
            ON CONFLICT (user_id, question_id) DO NOTHING
            """,
            (user_id, question_id),
            conn=conn,
            query_name="add_bookmark",
        )

    async def remove_bookmark(
        self,
        *,
        user_id: UUID,
        question_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> int:
        return await self.run(
            """
            DELETE FROM bookmarks
            WHERE user_id = %s AND question_id = %s
            """,
            (user_id, question_id),
            conn=conn,
            query_name="remove_bookmark",
        )

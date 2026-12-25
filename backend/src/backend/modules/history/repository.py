from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.core.database import BaseRepository
from backend.modules.history.schemas import HistoryAttemptOut


class HistoryRepository(BaseRepository):
    async def list_question_attempts(
        self,
        *,
        user_id: UUID,
        question_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> list[HistoryAttemptOut]:
        rows = await self.run(
            """
            SELECT
                id,
                question_id,
                answer,
                is_correct,
                marks_awarded::float8 AS marks_awarded,
                time_taken_sec,
                created_at
            FROM attempts
            WHERE user_id = %s AND question_id = %s
            ORDER BY created_at DESC
            """,
            (user_id, question_id),
            fetch="all",
            conn=conn,
            query_name="list_question_attempts",
        )
        return [
            HistoryAttemptOut(
                id=row["id"],
                question_id=row["question_id"],
                answer=row["answer"],
                is_correct=bool(row["is_correct"]),
                marks_awarded=float(row["marks_awarded"]),
                time_taken_sec=row["time_taken_sec"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

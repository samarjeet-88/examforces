from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.core.database import BaseRepository


class ProfileRepository(BaseRepository):
    async def get_profile_row(
        self,
        user_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, Any] | None:
        return await self.run(
            """
            SELECT u.id, u.full_name, u.email, r.name AS role, u.country,
                   u.preferred_exams, u.avatar_storage_key, u.created_at,
                   COALESCE(
                       CASE
                           WHEN s.last_active_day >= (now() AT TIME ZONE 'UTC')::date - 1
                               THEN s.current_streak
                           ELSE 0
                       END,
                       0
                   )::int AS current_streak
            FROM users u
            JOIN roles r ON r.id = u.role_id
            LEFT JOIN user_streaks s ON s.user_id = u.id
            WHERE u.id = %s
            """,
            (user_id,),
            fetch="one",
            conn=conn,
            query_name="get_profile_row",
        )

    async def get_active_exam_codes(
        self,
        codes: list[str],
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> set[str]:
        rows = await self.run(
            """
            SELECT code
            FROM exams
            WHERE is_active = TRUE AND code = ANY(%s)
            """,
            (codes,),
            fetch="all",
            conn=conn,
            query_name="profile_get_active_exam_codes",
        )
        return {str(row["code"]) for row in rows}

    async def update_profile(
        self,
        *,
        user_id: UUID,
        full_name: str,
        country: str,
        preferred_exams: list[str],
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, Any] | None:
        return await self.run(
            """
            UPDATE users
            SET full_name = %s,
                country = %s,
                preferred_exams = %s,
                updated_at = now()
            WHERE id = %s
            RETURNING
                id, full_name, email,
                (SELECT name FROM roles WHERE id = role_id) AS role,
                country, preferred_exams, avatar_storage_key, created_at
            """,
            (full_name, country, preferred_exams, user_id),
            fetch="one",
            conn=conn,
            query_name="update_profile",
        )

    async def set_avatar_key(
        self,
        *,
        user_id: UUID,
        avatar_storage_key: str | None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, Any] | None:
        return await self.run(
            """
            UPDATE users
            SET avatar_storage_key = %s,
                updated_at = now()
            WHERE id = %s
            RETURNING
                id, full_name, email,
                (SELECT name FROM roles WHERE id = role_id) AS role,
                country, preferred_exams, avatar_storage_key, created_at
            """,
            (avatar_storage_key, user_id),
            fetch="one",
            conn=conn,
            query_name="set_avatar_key",
        )

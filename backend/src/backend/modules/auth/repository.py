from datetime import datetime
from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.auth.schemas import ExamOut, ExamTopicCount, UserOut
from backend.modules.core.database import BaseRepository


class AuthRepository(BaseRepository):
    async def create_user(
        self,
        *,
        full_name: str,
        email: str,
        password_hash: str,
        country: str,
        preferred_exams: list[str],
        role_name: str = "USER",
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> UserOut:
        return await self.run(
            """
            INSERT INTO users (full_name, email, password_hash, country, preferred_exams, role_id)
            VALUES (
                %s, %s, %s, %s, %s,
                (SELECT id FROM roles WHERE name = %s)
            )
            RETURNING
                id, full_name, email,
                (SELECT name FROM roles WHERE id = role_id) AS role,
                country, preferred_exams, is_active, created_at
            """,
            (full_name, email, password_hash, country, preferred_exams, role_name),
            fetch="one",
            model=UserOut,
            conn=conn,
            query_name="create_user",
        )

    async def get_user_by_email_with_password(
        self,
        email: str,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, Any] | None:
        return await self.run(
            """
            SELECT u.id, u.full_name, u.email, r.name AS role, u.password_hash, u.country,
                   u.preferred_exams, u.is_active, u.created_at
            FROM users u
            JOIN roles r ON r.id = u.role_id
            WHERE u.email = %s
            """,
            (email,),
            fetch="one",
            conn=conn,
            query_name="get_user_by_email",
        )

    async def get_user_by_id(
        self,
        user_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> UserOut | None:
        return await self.run(
            """
            SELECT u.id, u.full_name, u.email, r.name AS role, u.country,
                   u.preferred_exams, u.is_active, u.created_at
            FROM users u
            JOIN roles r ON r.id = u.role_id
            WHERE u.id = %s
            """,
            (user_id,),
            fetch="one",
            model=UserOut,
            conn=conn,
            query_name="get_user_by_id",
        )

    async def insert_refresh_token(
        self,
        *,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> None:
        await self.run(
            """
            INSERT INTO refresh_tokens (user_id, token_hash, expires_at)
            VALUES (%s, %s, %s)
            """,
            (user_id, token_hash, expires_at),
            conn=conn,
            query_name="insert_refresh_token",
        )

    async def consume_refresh_token(
        self,
        token_hash: str,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> UUID | None:
        return await self.run(
            """
            DELETE FROM refresh_tokens
            WHERE token_hash = %s AND expires_at > now()
            RETURNING user_id
            """,
            (token_hash,),
            fetch="value",
            conn=conn,
            query_name="consume_refresh_token",
        )

    async def get_active_exams(
        self,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> list[ExamOut]:
        exam_rows = await self.run(
            """
            SELECT
                e.id,
                e.code,
                e.name,
                COUNT(DISTINCT qa.question_id)::int AS question_count
            FROM exams e
            LEFT JOIN exam_papers p
                ON p.exam || '_' || p.paper = e.code
            LEFT JOIN question_appearances qa
                ON qa.paper_id = p.id
            WHERE e.is_active = TRUE
            GROUP BY e.id, e.code, e.name
            ORDER BY e.code
            """,
            fetch="all",
            conn=conn,
            query_name="get_active_exams",
        )
        topic_rows = await self.run(
            """
            WITH RECURSIVE topic_ancestors AS (
                SELECT id AS topic_id, exam, slug AS ancestor_slug, name AS ancestor_name, parent_id
                FROM topics
                UNION ALL
                SELECT ta.topic_id, t.exam, t.slug, t.name, t.parent_id
                FROM topic_ancestors ta
                JOIN topics t ON t.id = ta.parent_id
            ),
            root_slugs AS (
                SELECT DISTINCT slug FROM topics WHERE parent_id IS NULL
            )
            SELECT
                ta.exam,
                ta.ancestor_slug AS slug,
                ta.ancestor_name AS name,
                COUNT(DISTINCT qt.question_id)::int AS question_count
            FROM question_topics qt
            JOIN topic_ancestors ta ON ta.topic_id = qt.topic_id
            WHERE ta.ancestor_slug IN (SELECT slug FROM root_slugs)
            GROUP BY ta.exam, ta.ancestor_slug, ta.ancestor_name
            ORDER BY ta.exam, question_count DESC, ta.ancestor_name ASC
            """,
            fetch="all",
            conn=conn,
            query_name="get_exam_topic_counts",
        )
        topics_by_exam: dict[str, list[ExamTopicCount]] = {}
        for row in topic_rows:
            exam_code = str(row["exam"])
            topics_by_exam.setdefault(exam_code, []).append(
                ExamTopicCount(
                    slug=str(row["slug"]),
                    name=str(row["name"]),
                    question_count=int(row["question_count"]),
                )
            )
        return [
            ExamOut(
                id=row["id"],
                code=str(row["code"]),
                name=str(row["name"]),
                question_count=int(row["question_count"]),
                topics=topics_by_exam.get(str(row["code"]), []),
            )
            for row in exam_rows
        ]

    async def subscribe_exam_waitlist(
        self,
        *,
        exam_code: str,
        email: str,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> bool:
        inserted_id = await self.run(
            """
            INSERT INTO exam_waitlist (exam_code, email)
            VALUES (%s, %s)
            ON CONFLICT (exam_code, email) DO NOTHING
            RETURNING id
            """,
            (exam_code, email),
            fetch="value",
            conn=conn,
            query_name="subscribe_exam_waitlist",
        )
        return inserted_id is not None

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
            query_name="get_active_exam_codes",
        )
        return {str(row["code"]) for row in rows}

    async def delete_refresh_token(
        self,
        token_hash: str,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> int:
        return await self.run(
            "DELETE FROM refresh_tokens WHERE token_hash = %s",
            (token_hash,),
            conn=conn,
            query_name="delete_refresh_token",
        )

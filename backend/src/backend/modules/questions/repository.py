import json
from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.core.database import BaseRepository
from backend.modules.questions.schemas import QuestionListItem, QuestionTopicOut


class QuestionRepository(BaseRepository):
    async def get_sync_rows_batch(
        self,
        *,
        after_q_no: int = 0,
        limit: int = 500,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> list[dict[str, Any]]:
        rows = await self.run(
            """
            WITH RECURSIVE topic_ancestors AS (
                SELECT id AS topic_id, slug AS ancestor_slug, parent_id
                FROM topics
                UNION ALL
                SELECT ta.topic_id, t.slug AS ancestor_slug, t.parent_id
                FROM topic_ancestors ta
                JOIN topics t ON t.id = ta.parent_id
            ),
            question_topic_slugs AS (
                SELECT
                    qt.question_id,
                    ARRAY_AGG(DISTINCT ta.ancestor_slug) AS topic_slugs
                FROM question_topics qt
                JOIN topic_ancestors ta ON ta.topic_id = qt.topic_id
                GROUP BY qt.question_id
            ),
            question_exam_meta AS (
                SELECT
                    qa.question_id,
                    ARRAY_AGG(DISTINCT p.exam || '_' || p.paper) AS exams,
                    ARRAY_AGG(DISTINCT p.year) AS years
                FROM question_appearances qa
                JOIN exam_papers p ON p.id = qa.paper_id
                GROUP BY qa.question_id
            )
            SELECT
                q.id::text AS id,
                q.q_no,
                q.statement_md,
                COALESCE(em.exams, ARRAY[]::text[]) AS exams,
                COALESCE(em.years, ARRAY[]::int[]) AS years,
                COALESCE(ts.topic_slugs, ARRAY[]::text[]) AS topics,
                q.difficulty
            FROM questions q
            LEFT JOIN question_exam_meta em ON em.question_id = q.id
            LEFT JOIN question_topic_slugs ts ON ts.question_id = q.id
            WHERE q.is_active = TRUE AND q.q_no > %s
            ORDER BY q.q_no ASC
            LIMIT %s
            """,
            (after_q_no, limit),
            fetch="all",
            conn=conn,
            query_name="get_questions_sync_rows_batch",
        )
        return [
            {
                "id": str(row["id"]),
                "q_no": int(row["q_no"]),
                "statement_md": str(row["statement_md"]),
                "exams": list(row["exams"] or []),
                "years": [int(y) for y in (row["years"] or [])],
                "topics": list(row["topics"] or []),
                "difficulty": row["difficulty"],
            }
            for row in rows
        ]

    async def hydrate_questions_by_ids(
        self,
        ids: list[str],
        *,
        user_id: UUID | None = None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> list[QuestionListItem]:
        if not ids:
            return []
        uuid_ids = [UUID(item) for item in ids]
        rows = await self.run(
            """
            SELECT
                q.id,
                q.q_no,
                q.statement_md,
                q.type,
                q.difficulty,
                COALESCE(app.marks, q.marks)::float8 AS marks,
                COALESCE(app.negative_marks, q.negative_marks)::float8 AS negative_marks,
                app.exam,
                app.year,
                COALESCE(tp.topics, '[]'::json) AS topics
            FROM questions q
            LEFT JOIN LATERAL (
                SELECT
                    p.exam || '_' || p.paper AS exam,
                    p.year,
                    qa.marks,
                    qa.negative_marks
                FROM question_appearances qa
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE qa.question_id = q.id
                ORDER BY p.year DESC, qa.question_number ASC
                LIMIT 1
            ) app ON TRUE
            LEFT JOIN LATERAL (
                SELECT JSON_AGG(
                    JSON_BUILD_OBJECT('slug', t.slug, 'name', t.name)
                    ORDER BY t.slug
                ) AS topics
                FROM question_topics qt
                JOIN topics t ON t.id = qt.topic_id
                WHERE qt.question_id = q.id
            ) tp ON TRUE
            WHERE q.id = ANY(%s) AND q.is_active = TRUE
            ORDER BY q.q_no ASC
            """,
            (uuid_ids,),
            fetch="all",
            conn=conn,
            query_name="hydrate_questions_by_ids",
        )
        statuses: dict[str, str] = {}
        if user_id is not None:
            status_rows = await self.run(
                """
                SELECT
                    q.id::text AS id,
                    EXISTS (
                        SELECT 1 FROM attempts a
                        WHERE a.user_id = %s AND a.question_id = q.id AND a.is_correct = TRUE
                    ) AS has_correct,
                    EXISTS (
                        SELECT 1 FROM attempts a
                        WHERE a.user_id = %s AND a.question_id = q.id
                    ) AS has_attempt,
                    EXISTS (
                        SELECT 1 FROM bookmarks b
                        WHERE b.user_id = %s AND b.question_id = q.id
                    ) AS is_bookmarked
                FROM questions q
                WHERE q.id = ANY(%s)
                """,
                (user_id, user_id, user_id, uuid_ids),
                fetch="all",
                conn=conn,
                query_name="hydrate_question_statuses",
            )
            for srow in status_rows:
                qid = str(srow["id"])
                if srow["has_correct"]:
                    statuses[qid] = "completed"
                elif srow["is_bookmarked"]:
                    statuses[qid] = "bookmarked"
                elif srow["has_attempt"]:
                    statuses[qid] = "wrong"
                else:
                    statuses[qid] = "uncompleted"

        by_id: dict[str, QuestionListItem] = {}
        for row in rows:
            raw_topics = row["topics"] or []
            topics = [
                QuestionTopicOut(slug=str(t["slug"]), name=str(t["name"])) for t in raw_topics
            ]
            qid_str = str(row["id"])
            item = QuestionListItem(
                id=row["id"],
                q_no=int(row["q_no"]),
                status=statuses.get(qid_str, "uncompleted"),
                statement_md=str(row["statement_md"]),
                exam=str(row["exam"]) if row["exam"] is not None else None,
                year=int(row["year"]) if row["year"] is not None else None,
                topics=topics,
                type=str(row["type"]),
                difficulty=str(row["difficulty"]) if row["difficulty"] is not None else None,
                marks=float(row["marks"]),
                negative_marks=float(row["negative_marks"]),
            )
            by_id[qid_str] = item
        return [by_id[item_id] for item_id in ids if item_id in by_id]

    async def list_questions_by_status(
        self,
        *,
        user_id: UUID,
        status: str,
        q: str | None = None,
        exams: tuple[str, ...] = (),
        years: tuple[int, ...] = (),
        topics: tuple[str, ...] = (),
        difficulties: tuple[str, ...] = (),
        limit: int = 20,
        offset: int = 0,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> tuple[list[str], int]:
        conditions: list[str] = ["q.is_active = TRUE"]
        params: list[Any] = []

        if status == "solved":
            conditions.append(
                """
                EXISTS (
                    SELECT 1 FROM attempts a
                    WHERE a.user_id = %s AND a.question_id = q.id AND a.is_correct = TRUE
                )
                """
            )
            params.append(user_id)
        elif status == "unsolved":
            conditions.append(
                """
                NOT EXISTS (
                    SELECT 1 FROM attempts a
                    WHERE a.user_id = %s AND a.question_id = q.id AND a.is_correct = TRUE
                )
                """
            )
            params.append(user_id)
        elif status == "bookmarked":
            conditions.append(
                """
                EXISTS (
                    SELECT 1 FROM bookmarks b
                    WHERE b.user_id = %s AND b.question_id = q.id
                )
                """
            )
            params.append(user_id)

        if q and q.strip():
            conditions.append("q.statement_md ILIKE %s")
            params.append(f"%{q.strip()}%")
        if exams:
            conditions.append(
                """
                EXISTS (
                    SELECT 1
                    FROM question_appearances qa
                    JOIN exam_papers p ON p.id = qa.paper_id
                    WHERE qa.question_id = q.id
                      AND (p.exam || '_' || p.paper) = ANY(%s)
                )
                """
            )
            params.append(list(exams))
        if years:
            conditions.append(
                """
                EXISTS (
                    SELECT 1
                    FROM question_appearances qa
                    JOIN exam_papers p ON p.id = qa.paper_id
                    WHERE qa.question_id = q.id AND p.year = ANY(%s)
                )
                """
            )
            params.append(list(years))
        if topics:
            conditions.append(
                """
                EXISTS (
                    WITH RECURSIVE topic_ancestors AS (
                        SELECT id AS topic_id, slug AS ancestor_slug, parent_id
                        FROM topics
                        UNION ALL
                        SELECT ta.topic_id, t.slug AS ancestor_slug, t.parent_id
                        FROM topic_ancestors ta
                        JOIN topics t ON t.id = ta.parent_id
                    )
                    SELECT 1
                    FROM question_topics qt
                    JOIN topic_ancestors ta ON ta.topic_id = qt.topic_id
                    WHERE qt.question_id = q.id AND ta.ancestor_slug = ANY(%s)
                )
                """
            )
            params.append(list(topics))
        if difficulties:
            conditions.append("q.difficulty = ANY(%s)")
            params.append(list(difficulties))

        where_sql = " AND ".join(conditions)
        sql = f"""
            SELECT
                q.id::text AS id,
                COUNT(*) OVER()::int AS total_count
            FROM questions q
            WHERE {where_sql}
            ORDER BY q.q_no ASC
            LIMIT %s OFFSET %s
        """
        params.extend([limit, offset])
        rows = await self.run(
            sql,
            tuple(params),
            fetch="all",
            conn=conn,
            query_name="list_questions_by_status",
        )
        total = int(rows[0]["total_count"]) if rows else 0
        return [str(row["id"]) for row in rows], total

    async def get_question_detail(
        self,
        question_id: UUID,
        *,
        user_id: UUID | None = None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, Any] | None:
        row = await self.run(
            """
            SELECT
                q.id,
                q.q_no,
                q.type,
                q.difficulty,
                q.statement_md,
                q.section,
                COALESCE(app.marks, q.marks)::float8 AS marks,
                COALESCE(app.negative_marks, q.negative_marks)::float8 AS negative_marks,
                COALESCE(app.key_status, q.key_status) AS key_status,
                app.exam,
                app.year,
                q.nat_min::float8 AS nat_min,
                q.nat_max::float8 AS nat_max,
                COALESCE(
                    (
                        SELECT JSON_AGG(
                            JSON_BUILD_OBJECT(
                                'label', o.label,
                                'text_md', o.text_md,
                                'is_correct', o.is_correct
                            ) ORDER BY o.label
                        )
                        FROM options o
                        WHERE o.question_id = q.id
                    ),
                    '[]'::json
                ) AS options,
                COALESCE(
                    (
                        SELECT JSON_AGG(
                            JSON_BUILD_OBJECT(
                                'id', a.id,
                                'kind', a.kind,
                                'storage_key', a.storage_key,
                                'alt_text', a.alt_text,
                                'position', a.position
                            ) ORDER BY a.position
                        )
                        FROM question_assets a
                        WHERE a.question_id = q.id AND a.kind = 'figure'
                    ),
                    '[]'::json
                ) AS assets,
                COALESCE(
                    (
                        SELECT JSON_AGG(
                            JSON_BUILD_OBJECT('slug', t.slug, 'name', t.name)
                            ORDER BY t.slug
                        )
                        FROM question_topics qt
                        JOIN topics t ON t.id = qt.topic_id
                        WHERE qt.question_id = q.id
                    ),
                    '[]'::json
                ) AS topics,
                (
                    SELECT id FROM questions pq
                    WHERE pq.is_active = TRUE AND pq.q_no < q.q_no
                    ORDER BY pq.q_no DESC LIMIT 1
                ) AS prev_question_id,
                (
                    SELECT id FROM questions nq
                    WHERE nq.is_active = TRUE AND nq.q_no > q.q_no
                    ORDER BY nq.q_no ASC LIMIT 1
                ) AS next_question_id
            FROM questions q
            LEFT JOIN LATERAL (
                SELECT
                    p.exam || '_' || p.paper AS exam,
                    p.year,
                    qa.marks,
                    qa.negative_marks,
                    qa.key_status
                FROM question_appearances qa
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE qa.question_id = q.id
                ORDER BY p.year DESC, qa.question_number ASC
                LIMIT 1
            ) app ON TRUE
            WHERE q.id = %s AND q.is_active = TRUE
            """,
            (question_id,),
            fetch="one",
            conn=conn,
            query_name="get_question_detail",
        )
        if row is None:
            return None

        is_bookmarked = False
        if user_id is not None:
            found = await self.run(
                "SELECT 1 FROM bookmarks WHERE user_id = %s AND question_id = %s",
                (user_id, question_id),
                fetch="value",
                conn=conn,
                query_name="check_question_bookmarked",
            )
            is_bookmarked = found is not None
        row["is_bookmarked"] = is_bookmarked
        return row

    async def insert_attempt(
        self,
        *,
        user_id: UUID,
        question_id: UUID,
        answer: dict[str, Any],
        is_correct: bool,
        marks_awarded: float,
        time_taken_sec: int | None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        row = await self.run(
            """
            INSERT INTO attempts (user_id, question_id, answer, is_correct, marks_awarded, time_taken_sec)
            VALUES (%s, %s, %s::jsonb, %s, %s, %s)
            RETURNING id, question_id, answer, is_correct, marks_awarded::float8 AS marks_awarded,
                      time_taken_sec, created_at
            """,
            (
                user_id,
                question_id,
                json.dumps(answer),
                is_correct,
                marks_awarded,
                time_taken_sec,
            ),
            fetch="one",
            conn=conn,
            query_name="insert_attempt",
        )
        return row

    async def upsert_user_streak(
        self,
        *,
        user_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> int:
        row = await self.run(
            """
            INSERT INTO user_streaks (
                user_id,
                current_streak,
                longest_streak,
                last_active_day,
                streak_started_on,
                longest_ended_on,
                updated_at
            )
            VALUES (
                %s,
                1,
                1,
                (now() AT TIME ZONE 'UTC')::date,
                (now() AT TIME ZONE 'UTC')::date,
                (now() AT TIME ZONE 'UTC')::date,
                now()
            )
            ON CONFLICT (user_id) DO UPDATE SET
                current_streak = CASE
                    WHEN user_streaks.last_active_day = (now() AT TIME ZONE 'UTC')::date
                        THEN user_streaks.current_streak
                    WHEN user_streaks.last_active_day = (now() AT TIME ZONE 'UTC')::date - 1
                        THEN user_streaks.current_streak + 1
                    ELSE 1
                END,
                longest_streak = CASE
                    WHEN user_streaks.last_active_day = (now() AT TIME ZONE 'UTC')::date
                        THEN user_streaks.longest_streak
                    WHEN user_streaks.last_active_day = (now() AT TIME ZONE 'UTC')::date - 1
                        THEN GREATEST(user_streaks.longest_streak, user_streaks.current_streak + 1)
                    ELSE GREATEST(user_streaks.longest_streak, 1)
                END,
                streak_started_on = CASE
                    WHEN user_streaks.last_active_day = (now() AT TIME ZONE 'UTC')::date
                        THEN user_streaks.streak_started_on
                    WHEN user_streaks.last_active_day = (now() AT TIME ZONE 'UTC')::date - 1
                        THEN user_streaks.streak_started_on
                    ELSE (now() AT TIME ZONE 'UTC')::date
                END,
                longest_ended_on = CASE
                    WHEN user_streaks.last_active_day = (now() AT TIME ZONE 'UTC')::date - 1
                         AND (user_streaks.current_streak + 1) > user_streaks.longest_streak
                        THEN (now() AT TIME ZONE 'UTC')::date
                    ELSE user_streaks.longest_ended_on
                END,
                last_active_day = (now() AT TIME ZONE 'UTC')::date,
                updated_at = now()
            RETURNING current_streak
            """,
            (user_id,),
            fetch="one",
            conn=conn,
            query_name="upsert_user_streak",
        )
        return int(row["current_streak"]) if row else 1

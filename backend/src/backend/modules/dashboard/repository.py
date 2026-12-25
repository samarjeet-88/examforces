from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.core.database import BaseRepository


class DashboardRepository(BaseRepository):
    async def get_question_counts(
        self,
        *,
        exams: tuple[str, ...] = (),
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, int]:
        if exams:
            rows = await self.run(
                """
                SELECT
                    COALESCE(q.difficulty, 'unknown') AS difficulty,
                    COUNT(DISTINCT q.id)::int AS total
                FROM questions q
                JOIN question_appearances qa ON qa.question_id = q.id
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE q.is_active = TRUE AND (p.exam || '_' || p.paper) = ANY(%s)
                GROUP BY COALESCE(q.difficulty, 'unknown')
                """,
                (list(exams),),
                fetch="all",
                conn=conn,
                query_name="dashboard_question_counts_by_exam",
            )
        else:
            rows = await self.run(
                """
                SELECT
                    COALESCE(q.difficulty, 'unknown') AS difficulty,
                    COUNT(DISTINCT q.id)::int AS total
                FROM questions q
                WHERE q.is_active = TRUE
                GROUP BY COALESCE(q.difficulty, 'unknown')
                """,
                fetch="all",
                conn=conn,
                query_name="dashboard_question_counts_all",
            )

        counts: dict[str, int] = {"easy": 0, "medium": 0, "hard": 0, "total": 0}
        for row in rows:
            diff = str(row["difficulty"]).lower()
            value = int(row["total"])
            counts["total"] += value
            if diff in ("easy", "medium", "hard"):
                counts[diff] = value
        return counts

    async def get_solved_counts(
        self,
        *,
        user_id: UUID,
        exams: tuple[str, ...] = (),
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, int]:
        if exams:
            rows = await self.run(
                """
                SELECT
                    COALESCE(q.difficulty, 'unknown') AS difficulty,
                    COUNT(DISTINCT q.id)::int AS solved
                FROM attempts a
                JOIN questions q ON q.id = a.question_id
                JOIN question_appearances qa ON qa.question_id = q.id
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE a.user_id = %s
                  AND a.is_correct = TRUE
                  AND q.is_active = TRUE
                  AND (p.exam || '_' || p.paper) = ANY(%s)
                GROUP BY COALESCE(q.difficulty, 'unknown')
                """,
                (user_id, list(exams)),
                fetch="all",
                conn=conn,
                query_name="dashboard_solved_counts_by_exam",
            )
        else:
            rows = await self.run(
                """
                SELECT
                    COALESCE(q.difficulty, 'unknown') AS difficulty,
                    COUNT(DISTINCT q.id)::int AS solved
                FROM attempts a
                JOIN questions q ON q.id = a.question_id
                WHERE a.user_id = %s
                  AND a.is_correct = TRUE
                  AND q.is_active = TRUE
                GROUP BY COALESCE(q.difficulty, 'unknown')
                """,
                (user_id,),
                fetch="all",
                conn=conn,
                query_name="dashboard_solved_counts_all",
            )

        counts: dict[str, int] = {"easy": 0, "medium": 0, "hard": 0, "total": 0}
        for row in rows:
            diff = str(row["difficulty"]).lower()
            value = int(row["solved"])
            counts["total"] += value
            if diff in ("easy", "medium", "hard"):
                counts[diff] = value
        return counts

    async def get_count_stats_row(
        self,
        *,
        user_id: UUID,
        exam: str,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        row = await self.run(
            """
            WITH scoped_questions AS (
                SELECT DISTINCT q.id
                FROM questions q
                JOIN question_appearances qa ON qa.question_id = q.id
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE q.is_active = TRUE
                  AND (p.exam || '_' || p.paper) = %s
            ),
            attempt_stats AS (
                SELECT
                    COUNT(DISTINCT a.question_id) FILTER (WHERE a.is_correct = TRUE)::int AS total_solved,
                    COUNT(*) FILTER (WHERE a.is_correct = TRUE)::float8
                        / NULLIF(COUNT(*), 0) * 100.0 AS accuracy,
                    COUNT(*) FILTER (
                        WHERE a.is_correct = TRUE
                          AND a.created_at >= now() - INTERVAL '7 days'
                    )::float8 / NULLIF(
                        COUNT(*) FILTER (WHERE a.created_at >= now() - INTERVAL '7 days'), 0
                    ) * 100.0 AS w0_accuracy,
                    COUNT(*) FILTER (
                        WHERE a.is_correct = TRUE
                          AND a.created_at >= now() - INTERVAL '14 days'
                          AND a.created_at < now() - INTERVAL '7 days'
                    )::float8 / NULLIF(
                        COUNT(*) FILTER (
                            WHERE a.created_at >= now() - INTERVAL '14 days'
                              AND a.created_at < now() - INTERVAL '7 days'
                        ), 0
                    ) * 100.0 AS w1_accuracy,
                    COUNT(*) FILTER (
                        WHERE a.is_correct = TRUE
                          AND a.created_at >= now() - INTERVAL '21 days'
                          AND a.created_at < now() - INTERVAL '14 days'
                    )::float8 / NULLIF(
                        COUNT(*) FILTER (
                            WHERE a.created_at >= now() - INTERVAL '21 days'
                              AND a.created_at < now() - INTERVAL '14 days'
                        ), 0
                    ) * 100.0 AS w2_accuracy,
                    COUNT(*) FILTER (
                        WHERE a.is_correct = TRUE
                          AND a.created_at >= now() - INTERVAL '28 days'
                          AND a.created_at < now() - INTERVAL '21 days'
                    )::float8 / NULLIF(
                        COUNT(*) FILTER (
                            WHERE a.created_at >= now() - INTERVAL '28 days'
                              AND a.created_at < now() - INTERVAL '21 days'
                        ), 0
                    ) * 100.0 AS w3_accuracy,
                    AVG(a.time_taken_sec) FILTER (WHERE a.time_taken_sec IS NOT NULL)::float8 AS avg_time_sec,
                    AVG(a.time_taken_sec) FILTER (
                        WHERE a.time_taken_sec IS NOT NULL
                          AND a.created_at >= now() - INTERVAL '7 days'
                    )::float8 AS curr_week_avg_time,
                    AVG(a.time_taken_sec) FILTER (
                        WHERE a.time_taken_sec IS NOT NULL
                          AND a.created_at >= now() - INTERVAL '14 days'
                          AND a.created_at < now() - INTERVAL '7 days'
                    )::float8 AS prev_week_avg_time
                FROM attempts a
                JOIN scoped_questions sq ON sq.id = a.question_id
                WHERE a.user_id = %s
            )
            SELECT
                s.total_solved,
                (SELECT COUNT(*)::int FROM scoped_questions) AS total_questions,
                COALESCE(s.accuracy, 0)::float8 AS accuracy,
                s.w0_accuracy::float8 AS w0_accuracy,
                s.w1_accuracy::float8 AS w1_accuracy,
                COALESCE(s.w2_accuracy, 0)::float8 AS w2_accuracy,
                COALESCE(s.w3_accuracy, 0)::float8 AS w3_accuracy,
                COALESCE(s.avg_time_sec, 0)::float8 AS avg_time_sec,
                s.curr_week_avg_time::float8 AS curr_week_avg_time,
                s.prev_week_avg_time::float8 AS prev_week_avg_time
            FROM attempt_stats s
            """,
            (exam, user_id),
            fetch="one",
            conn=conn,
            query_name="dashboard_count_stats",
        )
        return row or {
            "total_solved": 0,
            "total_questions": 0,
            "accuracy": 0.0,
            "w0_accuracy": None,
            "w1_accuracy": None,
            "w2_accuracy": 0.0,
            "w3_accuracy": 0.0,
            "avg_time_sec": 0.0,
            "curr_week_avg_time": None,
            "prev_week_avg_time": None,
        }

    async def get_streaks(
        self,
        *,
        user_id: UUID,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> tuple[int, int]:
        row = await self.run(
            """
            SELECT
                CASE
                    WHEN last_active_day >= (now() AT TIME ZONE 'UTC')::date - 1
                        THEN current_streak
                    ELSE 0
                END::int AS current_streak,
                longest_streak::int AS longest_streak
            FROM user_streaks
            WHERE user_id = %s
            """,
            (user_id,),
            fetch="one",
            conn=conn,
            query_name="dashboard_streaks_lookup",
        )
        if row is None:
            return 0, 0
        return int(row["current_streak"]), int(row["longest_streak"])

    async def get_topic_strength(
        self,
        *,
        user_id: UUID,
        exam: str,
        limit: int,
        offset: int,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        rows = await self.run(
            """
            WITH RECURSIVE topic_roots AS (
                SELECT id, slug, name, id AS root_id, slug AS root_slug, name AS root_name
                FROM topics
                WHERE exam = %s AND parent_id IS NULL
                UNION ALL
                SELECT t.id, t.slug, t.name, tr.root_id, tr.root_slug, tr.root_name
                FROM topics t
                JOIN topic_roots tr ON t.parent_id = tr.id
            ),
            primary_question_topic AS (
                SELECT DISTINCT ON (qt.question_id)
                    qt.question_id,
                    tr.root_id,
                    tr.root_slug,
                    tr.root_name
                FROM question_topics qt
                JOIN topic_roots tr ON tr.id = qt.topic_id
                JOIN questions q ON q.id = qt.question_id
                WHERE q.is_active = TRUE
                ORDER BY qt.question_id, tr.root_slug
            ),
            topic_totals AS (
                SELECT
                    root_id,
                    root_slug,
                    root_name,
                    COUNT(*)::int AS total_questions
                FROM primary_question_topic
                GROUP BY root_id, root_slug, root_name
            ),
            user_topic_attempts AS (
                SELECT
                    pqt.root_id,
                    COUNT(DISTINCT a.question_id)::int AS questions_attempted,
                    COUNT(DISTINCT a.question_id) FILTER (WHERE a.is_correct = TRUE)::int AS questions_solved,
                    COUNT(*)::int AS total_attempts,
                    COUNT(*) FILTER (WHERE a.is_correct = TRUE)::int AS correct_attempts
                FROM attempts a
                JOIN primary_question_topic pqt ON pqt.question_id = a.question_id
                WHERE a.user_id = %s
                GROUP BY pqt.root_id
            ),
            combined AS (
                SELECT
                    tt.root_id AS topic_id,
                    tt.root_slug AS slug,
                    tt.root_name AS name,
                    tt.total_questions,
                    COALESCE(ua.questions_attempted, 0)::int AS questions_attempted,
                    COALESCE(ua.questions_solved, 0)::int AS questions_solved,
                    COALESCE(ua.total_attempts, 0)::int AS total_attempts,
                    COALESCE(ua.correct_attempts, 0)::int AS correct_attempts,
                    (COALESCE(ua.questions_attempted, 0) >= 5) AS has_enough_attempts,
                    CASE
                        WHEN COALESCE(ua.questions_attempted, 0) >= 5
                        THEN ROUND((ua.correct_attempts::numeric / NULLIF(ua.total_attempts, 0)) * 100, 1)::float8
                        ELSE NULL
                    END AS accuracy
                FROM topic_totals tt
                LEFT JOIN user_topic_attempts ua ON ua.root_id = tt.root_id
            )
            SELECT
                topic_id,
                slug,
                name,
                total_questions,
                questions_attempted,
                questions_solved,
                total_attempts,
                correct_attempts,
                has_enough_attempts,
                accuracy,
                COUNT(*) OVER()::int AS total_count
            FROM combined
            WHERE questions_attempted >= 5
            ORDER BY
                accuracy ASC NULLS LAST,
                total_questions DESC,
                name ASC
            LIMIT %s OFFSET %s
            """,
            (exam, user_id, limit, offset),
            fetch="all",
            conn=conn,
            query_name="dashboard_topic_strength",
        )
        total = int(rows[0]["total_count"]) if rows else 0
        return rows, total

    async def get_retry_list(
        self,
        *,
        user_id: UUID,
        exam: str,
        limit: int = 5,
        offset: int = 0,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        rows = await self.run(
            """
            WITH wrong_questions AS (
                SELECT
                    a.question_id,
                    COUNT(*)::int AS total_attempts,
                    COUNT(*) FILTER (WHERE a.is_correct = FALSE)::int AS wrong_attempts,
                    ROUND(
                        (COUNT(*) FILTER (WHERE a.is_correct = TRUE)::numeric / NULLIF(COUNT(*), 0)) * 100,
                        1
                    )::float8 AS success_rate,
                    MAX(a.created_at) AS last_attempted_at
                FROM attempts a
                JOIN questions q ON q.id = a.question_id
                JOIN question_appearances qa ON qa.question_id = q.id
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE a.user_id = %s
                  AND q.is_active = TRUE
                  AND (p.exam || '_' || p.paper) = %s
                GROUP BY a.question_id
                HAVING COUNT(*) FILTER (WHERE a.is_correct = FALSE) > 0
            )
            SELECT
                q.id,
                q.q_no,
                q.statement_md,
                q.type,
                q.difficulty,
                app.exam,
                app.year,
                tp.name AS topic_name,
                tp.slug AS topic_slug,
                w.total_attempts,
                w.wrong_attempts,
                w.success_rate,
                w.last_attempted_at,
                COUNT(*) OVER()::int AS total_wrong
            FROM wrong_questions w
            JOIN questions q ON q.id = w.question_id
            LEFT JOIN LATERAL (
                SELECT p.exam || '_' || p.paper AS exam, p.year
                FROM question_appearances qa
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE qa.question_id = q.id
                ORDER BY p.year DESC, qa.question_number ASC
                LIMIT 1
            ) app ON TRUE
            LEFT JOIN LATERAL (
                SELECT t.slug, t.name
                FROM question_topics qt
                JOIN topics t ON t.id = qt.topic_id
                WHERE qt.question_id = q.id
                ORDER BY t.slug
                LIMIT 1
            ) tp ON TRUE
            ORDER BY w.success_rate ASC, w.wrong_attempts DESC, w.last_attempted_at DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, exam, limit, offset),
            fetch="all",
            conn=conn,
            query_name="dashboard_retry_list",
        )
        total_wrong = int(rows[0]["total_wrong"]) if rows else 0
        return rows, total_wrong

    async def get_paper_progress(
        self,
        *,
        user_id: UUID,
        exam: str,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> list[dict[str, Any]]:
        return await self.run(
            """
            SELECT
                (p.exam || ' ' || p.paper) AS paper,
                p.year,
                COUNT(DISTINCT qa.question_id)::int AS total,
                COUNT(DISTINCT qa.question_id) FILTER (
                    WHERE EXISTS (
                        SELECT 1 FROM attempts a
                        WHERE a.user_id = %s
                          AND a.question_id = qa.question_id
                          AND a.is_correct = TRUE
                    )
                )::int AS solved
            FROM exam_papers p
            JOIN question_appearances qa ON qa.paper_id = p.id
            JOIN questions q ON q.id = qa.question_id
            WHERE q.is_active = TRUE
              AND (p.exam || '_' || p.paper) = %s
            GROUP BY p.exam, p.paper, p.year
            ORDER BY p.year ASC
            """,
            (user_id, exam),
            fetch="all",
            conn=conn,
            query_name="dashboard_paper_progress",
        )

    async def get_calendar_days(
        self,
        *,
        user_id: UUID,
        days: int,
        exam: str | None = None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> list[dict[str, Any]]:
        if exam:
            return await self.run(
                """
                SELECT
                    (a.created_at AT TIME ZONE 'UTC')::date AS date,
                    COUNT(DISTINCT a.question_id)::int AS count
                FROM attempts a
                JOIN questions q ON q.id = a.question_id
                JOIN question_appearances qa ON qa.question_id = q.id
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE a.user_id = %s
                  AND a.is_correct = TRUE
                  AND q.is_active = TRUE
                  AND (p.exam || '_' || p.paper) = %s
                  AND a.created_at >= now() - make_interval(days => %s)
                GROUP BY (a.created_at AT TIME ZONE 'UTC')::date
                ORDER BY date ASC
                """,
                (user_id, exam, days),
                fetch="all",
                conn=conn,
                query_name="dashboard_calendar_by_exam",
            )
        return await self.run(
            """
            SELECT
                (a.created_at AT TIME ZONE 'UTC')::date AS date,
                COUNT(DISTINCT a.question_id)::int AS count
            FROM attempts a
            JOIN questions q ON q.id = a.question_id
            WHERE a.user_id = %s
              AND a.is_correct = TRUE
              AND q.is_active = TRUE
              AND a.created_at >= now() - make_interval(days => %s)
            GROUP BY (a.created_at AT TIME ZONE 'UTC')::date
            ORDER BY date ASC
            """,
            (user_id, days),
            fetch="all",
            conn=conn,
            query_name="dashboard_calendar_all",
        )

    async def get_recent_attempts(
        self,
        *,
        user_id: UUID,
        exam: str,
        limit: int,
        offset: int,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        rows = await self.run(
            """
            SELECT
                a.id,
                a.question_id,
                q.q_no,
                q.statement_md,
                q.type,
                q.difficulty,
                app.exam,
                app.year,
                tp.name AS topic_name,
                a.answer,
                a.is_correct,
                a.marks_awarded::float8 AS marks_awarded,
                a.time_taken_sec,
                a.created_at,
                COUNT(*) OVER()::int AS total_count
            FROM attempts a
            JOIN questions q ON q.id = a.question_id
            LEFT JOIN LATERAL (
                SELECT p.exam || '_' || p.paper AS exam, p.year
                FROM question_appearances qa
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE qa.question_id = q.id
                ORDER BY p.year DESC, qa.question_number ASC
                LIMIT 1
            ) app ON TRUE
            LEFT JOIN LATERAL (
                SELECT t.name
                FROM question_topics qt
                JOIN topics t ON t.id = qt.topic_id
                WHERE qt.question_id = q.id
                ORDER BY t.slug
                LIMIT 1
            ) tp ON TRUE
            WHERE a.user_id = %s
              AND q.is_active = TRUE
              AND app.exam = %s
            ORDER BY a.created_at DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, exam, limit, offset),
            fetch="all",
            conn=conn,
            query_name="dashboard_recent_attempts",
        )
        total = int(rows[0]["total_count"]) if rows else 0
        return rows, total

    async def get_bookmarks(
        self,
        *,
        user_id: UUID,
        exam: str,
        limit: int,
        offset: int,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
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
                tp.name AS topic_name,
                b.created_at AS bookmarked_at,
                COUNT(*) OVER()::int AS total_count
            FROM bookmarks b
            JOIN questions q ON q.id = b.question_id
            LEFT JOIN LATERAL (
                SELECT p.exam || '_' || p.paper AS exam, p.year, qa.marks, qa.negative_marks
                FROM question_appearances qa
                JOIN exam_papers p ON p.id = qa.paper_id
                WHERE qa.question_id = q.id
                ORDER BY p.year DESC, qa.question_number ASC
                LIMIT 1
            ) app ON TRUE
            LEFT JOIN LATERAL (
                SELECT t.name
                FROM question_topics qt
                JOIN topics t ON t.id = qt.topic_id
                WHERE qt.question_id = q.id
                ORDER BY t.slug
                LIMIT 1
            ) tp ON TRUE
            WHERE b.user_id = %s
              AND q.is_active = TRUE
              AND app.exam = %s
            ORDER BY b.created_at DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, exam, limit, offset),
            fetch="all",
            conn=conn,
            query_name="dashboard_bookmarks",
        )
        total = int(rows[0]["total_count"]) if rows else 0
        return rows, total

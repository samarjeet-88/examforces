from backend.modules.auth.schemas import UserOut
from backend.modules.core.logging import BaseLogger
from backend.modules.core.response import PaginatedResponse
from backend.modules.dashboard.repository import DashboardRepository
from backend.modules.dashboard.schemas import (
    BookmarkListItem,
    CalendarDayItem,
    CalendarOut,
    CountStatsOut,
    DashboardProgressOut,
    DashboardSummaryOut,
    DifficultyBreakdown,
    DifficultyProgress,
    PaperProgressItem,
    RecentAttemptItem,
    RetryQuestionItem,
    TopicStrengthItem,
)
from backend.modules.utils.pagination import PaginationParams, paginate_response


def resolve_single_exam(exam: str | None, current_user: UserOut) -> str:
    if exam and exam.strip():
        return exam.strip().upper().replace("-", "_")
    if current_user.preferred_exams:
        return current_user.preferred_exams[0]
    return "GATE_DA"


class DashboardService(BaseLogger):
    def __init__(self, *, repo: DashboardRepository) -> None:
        self._repo = repo

    async def get_summary(
        self,
        *,
        exams: tuple[str, ...],
        current_user: UserOut | None,
    ) -> DashboardSummaryOut:
        if exams:
            effective_exams = exams
        elif current_user is not None and current_user.preferred_exams:
            effective_exams = tuple(current_user.preferred_exams)
        else:
            effective_exams = ()

        counts = await self._repo.get_question_counts(exams=effective_exams)
        if current_user is not None:
            solved = await self._repo.get_solved_counts(
                user_id=current_user.id,
                exams=effective_exams,
            )
        else:
            solved = {"easy": 0, "medium": 0, "hard": 0, "total": 0}

        total_questions = counts["total"]
        total_solved = solved["total"]
        solved_percentage = (
            round((total_solved / total_questions) * 100, 1) if total_questions > 0 else 0.0
        )

        return DashboardSummaryOut(
            total_questions=total_questions,
            total_solved=total_solved,
            solved_percentage=solved_percentage,
            exams=list(effective_exams),
            by_difficulty=DifficultyBreakdown(
                easy=DifficultyProgress(solved=solved["easy"], total=counts["easy"]),
                medium=DifficultyProgress(solved=solved["medium"], total=counts["medium"]),
                hard=DifficultyProgress(solved=solved["hard"], total=counts["hard"]),
            ),
        )

    async def get_count_stats(
        self,
        *,
        exam: str | None,
        current_user: UserOut,
    ) -> CountStatsOut:
        effective_exam = resolve_single_exam(exam, current_user)
        row = await self._repo.get_count_stats_row(
            user_id=current_user.id,
            exam=effective_exam,
        )
        current_streak, longest_streak = await self._repo.get_streaks(user_id=current_user.id)

        total_solved = int(row["total_solved"])
        total_questions = int(row["total_questions"])
        solved_percentage = (
            round((total_solved / total_questions) * 100, 1) if total_questions > 0 else 0.0
        )
        accuracy = round(float(row["accuracy"]), 1)
        w0_raw = row["w0_accuracy"]
        w1_raw = row["w1_accuracy"]
        w0 = round(float(w0_raw), 1) if w0_raw is not None else 0.0
        w1 = round(float(w1_raw), 1) if w1_raw is not None else 0.0
        w2 = round(float(row["w2_accuracy"]), 1)
        w3 = round(float(row["w3_accuracy"]), 1)
        accuracy_delta = round(w0 - w1, 1) if w0_raw is not None and w1_raw is not None else None

        avg_time_sec = round(float(row["avg_time_sec"]), 1)
        curr_time_raw = row["curr_week_avg_time"]
        prev_time_raw = row["prev_week_avg_time"]
        avg_time_delta = (
            round(float(curr_time_raw) - float(prev_time_raw), 1)
            if curr_time_raw is not None and prev_time_raw is not None
            else None
        )

        return CountStatsOut(
            exam=effective_exam,
            total_solved=total_solved,
            total_questions=total_questions,
            solved_percentage=solved_percentage,
            accuracy=accuracy,
            accuracy_delta=accuracy_delta,
            weekly_accuracy=[w3, w2, w1, w0],
            current_streak=current_streak,
            longest_streak=longest_streak,
            avg_time_sec=avg_time_sec,
            avg_time_delta_sec=avg_time_delta,
        )

    async def get_topic_strength(
        self,
        *,
        exam: str | None,
        current_user: UserOut,
        params: PaginationParams,
    ) -> PaginatedResponse[TopicStrengthItem]:
        effective_exam = resolve_single_exam(exam, current_user)
        rows, total = await self._repo.get_topic_strength(
            user_id=current_user.id,
            exam=effective_exam,
            limit=params.limit,
            offset=params.offset,
        )
        items = [
            TopicStrengthItem(
                topic_id=row["topic_id"],
                slug=str(row["slug"]),
                name=str(row["name"]),
                total_questions=int(row["total_questions"]),
                questions_attempted=int(row["questions_attempted"]),
                questions_solved=int(row["questions_solved"]),
                total_attempts=int(row["total_attempts"]),
                correct_attempts=int(row["correct_attempts"]),
                has_enough_attempts=bool(row["has_enough_attempts"]),
                accuracy=float(row["accuracy"]) if row["accuracy"] is not None else None,
            )
            for row in rows
        ]
        return paginate_response(items, total=total, params=params, message="OK")

    async def get_retry_list(
        self,
        *,
        exam: str | None,
        current_user: UserOut,
        params: PaginationParams,
    ) -> PaginatedResponse[RetryQuestionItem]:
        effective_exam = resolve_single_exam(exam, current_user)
        rows, total_wrong = await self._repo.get_retry_list(
            user_id=current_user.id,
            exam=effective_exam,
            limit=params.limit,
            offset=params.offset,
        )
        items = [
            RetryQuestionItem(
                id=row["id"],
                q_no=int(row["q_no"]),
                statement_md=str(row["statement_md"]),
                type=str(row["type"]),
                difficulty=str(row["difficulty"]) if row["difficulty"] is not None else None,
                exam=str(row["exam"]) if row["exam"] is not None else None,
                year=int(row["year"]) if row["year"] is not None else None,
                topic_name=str(row["topic_name"]) if row["topic_name"] is not None else None,
                topic_slug=str(row["topic_slug"]) if row["topic_slug"] is not None else None,
                total_attempts=int(row["total_attempts"]),
                wrong_attempts=int(row["wrong_attempts"]),
                success_rate=float(row["success_rate"]),
                last_attempted_at=row["last_attempted_at"],
            )
            for row in rows
        ]
        return paginate_response(items, total=total_wrong, params=params, message="OK")

    async def get_progress(
        self,
        *,
        exam: str | None,
        current_user: UserOut,
    ) -> DashboardProgressOut:
        effective_exam = resolve_single_exam(exam, current_user)
        paper_rows = await self._repo.get_paper_progress(
            user_id=current_user.id,
            exam=effective_exam,
        )
        counts = await self._repo.get_question_counts(exams=(effective_exam,))
        solved = await self._repo.get_solved_counts(
            user_id=current_user.id,
            exams=(effective_exam,),
        )
        return DashboardProgressOut(
            exam=effective_exam,
            total_solved=solved["total"],
            total_questions=counts["total"],
            by_paper=[
                PaperProgressItem(
                    paper=str(r["paper"]),
                    year=int(r["year"]),
                    solved=int(r["solved"]),
                    total=int(r["total"]),
                )
                for r in paper_rows
            ],
            by_difficulty=DifficultyBreakdown(
                easy=DifficultyProgress(solved=solved["easy"], total=counts["easy"]),
                medium=DifficultyProgress(solved=solved["medium"], total=counts["medium"]),
                hard=DifficultyProgress(solved=solved["hard"], total=counts["hard"]),
            ),
        )

    async def get_calendar(
        self,
        *,
        days: int,
        exam: str | None,
        current_user: UserOut,
    ) -> CalendarOut:
        normalized_exam = exam.strip().upper().replace("-", "_") if exam and exam.strip() else None
        rows = await self._repo.get_calendar_days(
            user_id=current_user.id,
            days=days,
            exam=normalized_exam,
        )
        current_streak, _ = await self._repo.get_streaks(user_id=current_user.id)
        items = [CalendarDayItem(date=row["date"], count=int(row["count"])) for row in rows]
        return CalendarOut(
            days=days,
            exam=normalized_exam,
            total_solved_in_range=sum(item.count for item in items),
            current_streak=current_streak,
            items=items,
        )

    async def get_recent_attempts(
        self,
        *,
        exam: str | None,
        current_user: UserOut,
        params: PaginationParams,
    ) -> PaginatedResponse[RecentAttemptItem]:
        effective_exam = resolve_single_exam(exam, current_user)
        rows, total = await self._repo.get_recent_attempts(
            user_id=current_user.id,
            exam=effective_exam,
            limit=params.limit,
            offset=params.offset,
        )
        items = [
            RecentAttemptItem(
                id=row["id"],
                question_id=row["question_id"],
                q_no=int(row["q_no"]),
                statement_md=str(row["statement_md"]),
                type=str(row["type"]),
                difficulty=str(row["difficulty"]) if row["difficulty"] is not None else None,
                exam=str(row["exam"]) if row["exam"] is not None else None,
                year=int(row["year"]) if row["year"] is not None else None,
                topic_name=str(row["topic_name"]) if row["topic_name"] is not None else None,
                answer=row["answer"],
                is_correct=bool(row["is_correct"]),
                marks_awarded=float(row["marks_awarded"]),
                time_taken_sec=row["time_taken_sec"],
                created_at=row["created_at"],
            )
            for row in rows
        ]
        return paginate_response(items, total=total, params=params, message="OK")

    async def get_bookmarks(
        self,
        *,
        exam: str | None,
        current_user: UserOut,
        params: PaginationParams,
    ) -> PaginatedResponse[BookmarkListItem]:
        effective_exam = resolve_single_exam(exam, current_user)
        rows, total = await self._repo.get_bookmarks(
            user_id=current_user.id,
            exam=effective_exam,
            limit=params.limit,
            offset=params.offset,
        )
        items = [
            BookmarkListItem(
                id=row["id"],
                q_no=int(row["q_no"]),
                statement_md=str(row["statement_md"]),
                type=str(row["type"]),
                difficulty=str(row["difficulty"]) if row["difficulty"] is not None else None,
                marks=float(row["marks"]),
                negative_marks=float(row["negative_marks"]),
                exam=str(row["exam"]) if row["exam"] is not None else None,
                year=int(row["year"]) if row["year"] is not None else None,
                topic_name=str(row["topic_name"]) if row["topic_name"] is not None else None,
                bookmarked_at=row["bookmarked_at"],
            )
            for row in rows
        ]
        return paginate_response(items, total=total, params=params, message="OK")

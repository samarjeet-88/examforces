from datetime import date, datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class DifficultyProgress(BaseModel):
    solved: int = 0
    total: int = 0


class DifficultyBreakdown(BaseModel):
    easy: DifficultyProgress
    medium: DifficultyProgress
    hard: DifficultyProgress


class DashboardSummaryOut(BaseModel):
    total_questions: int
    total_solved: int
    solved_percentage: float
    exams: list[str]
    by_difficulty: DifficultyBreakdown


class CountStatsOut(BaseModel):
    exam: str | None = None
    total_solved: int
    total_questions: int
    solved_percentage: float
    accuracy: float
    accuracy_delta: float | None = None
    weekly_accuracy: list[float] = Field(default_factory=list)
    current_streak: int
    longest_streak: int
    avg_time_sec: float
    avg_time_delta_sec: float | None = None


class TopicStrengthItem(BaseModel):
    topic_id: UUID
    slug: str
    name: str
    total_questions: int
    questions_attempted: int
    questions_solved: int
    total_attempts: int
    correct_attempts: int
    has_enough_attempts: bool
    accuracy: float | None = None


class RetryQuestionItem(BaseModel):
    id: UUID
    q_no: int
    statement_md: str
    type: str
    difficulty: str | None = None
    exam: str | None = None
    year: int | None = None
    topic_name: str | None = None
    topic_slug: str | None = None
    total_attempts: int
    wrong_attempts: int
    success_rate: float
    last_attempted_at: datetime


class RetryListOut(BaseModel):
    total_wrong: int
    items: list[RetryQuestionItem] = Field(default_factory=list)


class PaperProgressItem(BaseModel):
    paper: str
    year: int
    solved: int
    total: int


class DashboardProgressOut(BaseModel):
    exam: str | None = None
    total_solved: int
    total_questions: int
    by_paper: list[PaperProgressItem] = Field(default_factory=list)
    by_difficulty: DifficultyBreakdown


class CalendarDayItem(BaseModel):
    date: date
    count: int


class CalendarOut(BaseModel):
    days: int
    exam: str | None = None
    total_solved_in_range: int
    current_streak: int
    items: list[CalendarDayItem] = Field(default_factory=list)


class RecentAttemptItem(BaseModel):
    id: UUID
    question_id: UUID
    q_no: int
    statement_md: str
    type: str
    difficulty: str | None = None
    exam: str | None = None
    year: int | None = None
    topic_name: str | None = None
    answer: dict[str, Any]
    is_correct: bool
    marks_awarded: float
    time_taken_sec: int | None = None
    created_at: datetime


class BookmarkListItem(BaseModel):
    id: UUID
    q_no: int
    statement_md: str
    type: str
    difficulty: str | None = None
    marks: float
    negative_marks: float
    exam: str | None = None
    year: int | None = None
    topic_name: str | None = None
    bookmarked_at: datetime

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class QuestionTopicOut(BaseModel):
    slug: str
    name: str


class QuestionOptionOut(BaseModel):
    label: str
    text_md: str


class QuestionAssetOut(BaseModel):
    id: UUID | None = None
    kind: str
    url: str
    alt_text: str | None = None
    position: int = 0


class QuestionDetailOut(BaseModel):
    id: UUID
    q_no: int
    exam: str | None = None
    year: int | None = None
    section: str | None = None
    type: str
    difficulty: str | None = None
    marks: float
    negative_marks: float
    key_status: str = "normal"
    statement_md: str
    options: list[QuestionOptionOut] = Field(default_factory=list)
    assets: list[QuestionAssetOut] = Field(default_factory=list)
    topics: list[QuestionTopicOut] = Field(default_factory=list)
    is_bookmarked: bool = False
    prev_question_id: UUID | None = None
    next_question_id: UUID | None = None


class AttemptSubmitRequest(BaseModel):
    answer: dict[str, Any]
    time_taken_sec: int | None = Field(default=None, ge=0, le=86400)


class AttemptResultOut(BaseModel):
    id: UUID
    question_id: UUID
    answer: dict[str, Any]
    is_correct: bool
    marks_awarded: float
    time_taken_sec: int | None = None
    created_at: datetime
    correct_answer: dict[str, Any]
    current_streak: int = 0


class QuestionListItem(BaseModel):
    id: UUID
    q_no: int
    status: str = "uncompleted"
    statement_md: str
    exam: str | None = None
    year: int | None = None
    topics: list[QuestionTopicOut] = Field(default_factory=list)
    type: str
    difficulty: str | None = None
    marks: float
    negative_marks: float


@dataclass(frozen=True)
class QuestionListFilters:
    q: str | None = None
    exams: tuple[str, ...] = ()
    years: tuple[int, ...] = ()
    topics: tuple[str, ...] = ()
    difficulties: tuple[str, ...] = ()
    status: str | None = None

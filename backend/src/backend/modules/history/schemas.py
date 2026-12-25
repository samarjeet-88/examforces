from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class HistoryAttemptOut(BaseModel):
    id: UUID
    question_id: UUID
    answer: dict[str, Any]
    is_correct: bool
    marks_awarded: float
    time_taken_sec: int | None = None
    created_at: datetime

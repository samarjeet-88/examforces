from uuid import UUID

from backend.modules.core.logging import BaseLogger
from backend.modules.history.repository import HistoryRepository
from backend.modules.history.schemas import HistoryAttemptOut


class HistoryService(BaseLogger):
    def __init__(self, *, repo: HistoryRepository) -> None:
        self._repo = repo

    async def list_question_attempts(
        self,
        *,
        user_id: UUID,
        question_id: UUID,
    ) -> list[HistoryAttemptOut]:
        return await self._repo.list_question_attempts(
            user_id=user_id,
            question_id=question_id,
        )

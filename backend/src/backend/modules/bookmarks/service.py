from uuid import UUID

from backend.modules.bookmarks.repository import BookmarkRepository
from backend.modules.bookmarks.schemas import BookmarkOut
from backend.modules.core.exceptions import NotFoundError
from backend.modules.core.logging import BaseLogger


class BookmarkService(BaseLogger):
    def __init__(self, *, repo: BookmarkRepository) -> None:
        self._repo = repo

    async def add_bookmark(self, *, user_id: UUID, question_id: UUID) -> BookmarkOut:
        exists = await self._repo.question_exists(question_id)
        if not exists:
            raise NotFoundError("Question not found.")
        await self._repo.add_bookmark(user_id=user_id, question_id=question_id)
        return BookmarkOut(question_id=question_id, bookmarked=True)

    async def remove_bookmark(self, *, user_id: UUID, question_id: UUID) -> BookmarkOut:
        await self._repo.remove_bookmark(user_id=user_id, question_id=question_id)
        return BookmarkOut(question_id=question_id, bookmarked=False)

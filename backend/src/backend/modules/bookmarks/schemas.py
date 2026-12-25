from uuid import UUID

from pydantic import BaseModel


class BookmarkOut(BaseModel):
    question_id: UUID
    bookmarked: bool

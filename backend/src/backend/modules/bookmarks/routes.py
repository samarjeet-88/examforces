from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from backend.modules.auth.routes import CurrentUserDep
from backend.modules.bookmarks.repository import BookmarkRepository
from backend.modules.bookmarks.schemas import BookmarkOut
from backend.modules.bookmarks.service import BookmarkService
from backend.modules.core.database import Database, get_database
from backend.modules.core.response import ApiResponse, BaseResponse

router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])


def get_bookmark_service(
    db: Annotated[Database, Depends(get_database)],
) -> BookmarkService:
    return BookmarkService(repo=BookmarkRepository(db))


BookmarkServiceDep = Annotated[BookmarkService, Depends(get_bookmark_service)]


@router.post("/{question_id}", response_model=BaseResponse[BookmarkOut], status_code=201)
async def add_bookmark(
    question_id: UUID,
    current_user: CurrentUserDep,
    service: BookmarkServiceDep,
) -> JSONResponse:
    result = await service.add_bookmark(user_id=current_user.id, question_id=question_id)
    return ApiResponse.created(data=result.model_dump(mode="json"), message="Bookmarked")


@router.delete("/{question_id}", response_model=BaseResponse[BookmarkOut])
async def remove_bookmark(
    question_id: UUID,
    current_user: CurrentUserDep,
    service: BookmarkServiceDep,
) -> JSONResponse:
    result = await service.remove_bookmark(user_id=current_user.id, question_id=question_id)
    return ApiResponse.ok(data=result.model_dump(mode="json"), message="Bookmark removed")

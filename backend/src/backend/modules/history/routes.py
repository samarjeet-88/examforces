from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from backend.modules.auth.routes import CurrentUserDep
from backend.modules.core.database import Database, get_database
from backend.modules.core.response import ApiResponse, BaseResponse
from backend.modules.history.repository import HistoryRepository
from backend.modules.history.schemas import HistoryAttemptOut
from backend.modules.history.service import HistoryService

router = APIRouter(prefix="/history", tags=["history"])


def get_history_service(
    db: Annotated[Database, Depends(get_database)],
) -> HistoryService:
    return HistoryService(repo=HistoryRepository(db))


HistoryServiceDep = Annotated[HistoryService, Depends(get_history_service)]


@router.get("/{question_id}", response_model=BaseResponse[list[HistoryAttemptOut]])
async def list_question_history(
    question_id: UUID,
    current_user: CurrentUserDep,
    service: HistoryServiceDep,
) -> JSONResponse:
    items = await service.list_question_attempts(
        user_id=current_user.id,
        question_id=question_id,
    )
    return ApiResponse.ok(data=[item.model_dump(mode="json") for item in items], message="OK")

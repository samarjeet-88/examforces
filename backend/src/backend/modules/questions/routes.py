from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from backend.modules.auth.routes import CurrentUserDep
from backend.modules.core.config import Settings, get_settings
from backend.modules.core.database import Database, get_database
from backend.modules.core.response import ApiResponse, BaseResponse, PaginatedResponse
from backend.modules.questions.repository import QuestionRepository
from backend.modules.questions.schemas import (
    AttemptResultOut,
    AttemptSubmitRequest,
    QuestionDetailOut,
    QuestionListFilters,
    QuestionListItem,
)
from backend.modules.questions.service import QuestionService
from backend.modules.search import MeilisearchClient, SearchSearcher, get_search_client
from backend.modules.storage import BaseStorage, create_storage
from backend.modules.utils.auth import OptionalUserDep
from backend.modules.utils.pagination import PaginationDep

router = APIRouter(prefix="/questions", tags=["questions"])

DifficultyFilter = Literal["easy", "medium", "hard"]
StatusFilter = Literal["all", "solved", "unsolved", "bookmarked"]


def _get_optional_storage(settings: Settings) -> BaseStorage | None:
    if not settings.aws_s3_bucket:
        return None
    return create_storage(settings)


def get_question_service(
    db: Annotated[Database, Depends(get_database)],
    search_client: Annotated[MeilisearchClient, Depends(get_search_client)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> QuestionService:
    return QuestionService(
        db=db,
        repo=QuestionRepository(db),
        searcher=SearchSearcher(search_client),
        index_name=settings.meilisearch_questions_index,
        storage=_get_optional_storage(settings),
    )


QuestionServiceDep = Annotated[QuestionService, Depends(get_question_service)]


@router.get("", response_model=PaginatedResponse[QuestionListItem])
async def list_questions(
    params: PaginationDep,
    current_user: OptionalUserDep,
    service: QuestionServiceDep,
    q: Annotated[str | None, Query(max_length=200)] = None,
    exam: Annotated[list[str] | None, Query()] = None,
    year: Annotated[list[int] | None, Query()] = None,
    topic: Annotated[list[str] | None, Query()] = None,
    difficulty: Annotated[list[DifficultyFilter] | None, Query()] = None,
    status: Annotated[StatusFilter | None, Query()] = None,
) -> JSONResponse:
    normalized_exams = tuple(e.strip().upper().replace("-", "_") for e in (exam or []) if e.strip())
    normalized_topics = tuple(t.strip().lower() for t in (topic or []) if t.strip())
    effective_status = None if not status or status == "all" else status
    filters = QuestionListFilters(
        q=q,
        exams=normalized_exams,
        years=tuple(year or ()),
        topics=normalized_topics,
        difficulties=tuple(difficulty or ()),
        status=effective_status,
    )
    result = await service.list_questions(filters, params, current_user)
    return JSONResponse(status_code=200, content=result.model_dump(mode="json"))


@router.get("/{question_id}", response_model=BaseResponse[QuestionDetailOut])
async def get_question_detail(
    question_id: UUID,
    current_user: OptionalUserDep,
    service: QuestionServiceDep,
) -> JSONResponse:
    detail = await service.get_question_detail(question_id, current_user)
    return ApiResponse.ok(data=detail.model_dump(mode="json"), message="OK")


@router.post(
    "/{question_id}/attempts",
    response_model=BaseResponse[AttemptResultOut],
    status_code=201,
)
async def submit_attempt(
    question_id: UUID,
    payload: AttemptSubmitRequest,
    current_user: CurrentUserDep,
    service: QuestionServiceDep,
) -> JSONResponse:
    result = await service.submit_attempt(
        question_id=question_id,
        user_id=current_user.id,
        payload=payload,
    )
    return ApiResponse.created(data=result.model_dump(mode="json"), message="Attempt submitted")

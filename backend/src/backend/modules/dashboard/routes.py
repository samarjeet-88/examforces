from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from backend.modules.auth.routes import CurrentUserDep
from backend.modules.core.database import Database, get_database
from backend.modules.core.response import ApiResponse, BaseResponse, PaginatedResponse
from backend.modules.dashboard.repository import DashboardRepository
from backend.modules.dashboard.schemas import (
    BookmarkListItem,
    CalendarOut,
    CountStatsOut,
    DashboardProgressOut,
    DashboardSummaryOut,
    RecentAttemptItem,
    RetryQuestionItem,
    TopicStrengthItem,
)
from backend.modules.dashboard.service import DashboardService
from backend.modules.utils.auth import OptionalUserDep
from backend.modules.utils.pagination import PaginationDep

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def get_dashboard_service(
    db: Annotated[Database, Depends(get_database)],
) -> DashboardService:
    return DashboardService(repo=DashboardRepository(db))


DashboardServiceDep = Annotated[DashboardService, Depends(get_dashboard_service)]


@router.get("/summary", response_model=BaseResponse[DashboardSummaryOut])
async def get_summary(
    current_user: OptionalUserDep,
    service: DashboardServiceDep,
    exam: Annotated[list[str] | None, Query()] = None,
) -> JSONResponse:
    normalized_exams = tuple(e.strip().upper().replace("-", "_") for e in (exam or []) if e.strip())
    summary = await service.get_summary(exams=normalized_exams, current_user=current_user)
    return ApiResponse.ok(data=summary.model_dump(mode="json"), message="OK")


@router.get("/count-stats", response_model=BaseResponse[CountStatsOut])
async def get_count_stats(
    current_user: CurrentUserDep,
    service: DashboardServiceDep,
    exam: Annotated[str | None, Query()] = None,
) -> JSONResponse:
    stats = await service.get_count_stats(exam=exam, current_user=current_user)
    return ApiResponse.ok(data=stats.model_dump(mode="json"), message="OK")


@router.get("/topic-strength", response_model=PaginatedResponse[TopicStrengthItem])
async def get_topic_strength(
    current_user: CurrentUserDep,
    service: DashboardServiceDep,
    params: PaginationDep,
    exam: Annotated[str | None, Query()] = None,
) -> JSONResponse:
    result = await service.get_topic_strength(
        exam=exam,
        current_user=current_user,
        params=params,
    )
    return JSONResponse(status_code=200, content=result.model_dump(mode="json"))


@router.get("/retry-list", response_model=PaginatedResponse[RetryQuestionItem])
async def get_retry_list(
    current_user: CurrentUserDep,
    service: DashboardServiceDep,
    params: PaginationDep,
    exam: Annotated[str | None, Query()] = None,
) -> JSONResponse:
    result = await service.get_retry_list(
        exam=exam,
        current_user=current_user,
        params=params,
    )
    return JSONResponse(status_code=200, content=result.model_dump(mode="json"))


@router.get("/progress", response_model=BaseResponse[DashboardProgressOut])
async def get_progress(
    current_user: CurrentUserDep,
    service: DashboardServiceDep,
    exam: Annotated[str | None, Query()] = None,
) -> JSONResponse:
    result = await service.get_progress(exam=exam, current_user=current_user)
    return ApiResponse.ok(data=result.model_dump(mode="json"), message="OK")


@router.get("/calendar", response_model=BaseResponse[CalendarOut])
async def get_calendar(
    current_user: CurrentUserDep,
    service: DashboardServiceDep,
    days: Annotated[int, Query(ge=30, le=366)] = 365,
    exam: Annotated[str | None, Query()] = None,
) -> JSONResponse:
    result = await service.get_calendar(days=days, exam=exam, current_user=current_user)
    return ApiResponse.ok(data=result.model_dump(mode="json"), message="OK")


@router.get("/recent-attempts", response_model=PaginatedResponse[RecentAttemptItem])
async def get_recent_attempts(
    current_user: CurrentUserDep,
    service: DashboardServiceDep,
    params: PaginationDep,
    exam: Annotated[str | None, Query()] = None,
) -> JSONResponse:
    result = await service.get_recent_attempts(
        exam=exam,
        current_user=current_user,
        params=params,
    )
    return JSONResponse(status_code=200, content=result.model_dump(mode="json"))


@router.get("/bookmarks", response_model=PaginatedResponse[BookmarkListItem])
async def get_bookmarks(
    current_user: CurrentUserDep,
    service: DashboardServiceDep,
    params: PaginationDep,
    exam: Annotated[str | None, Query()] = None,
) -> JSONResponse:
    result = await service.get_bookmarks(
        exam=exam,
        current_user=current_user,
        params=params,
    )
    return JSONResponse(status_code=200, content=result.model_dump(mode="json"))

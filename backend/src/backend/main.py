from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Any

import structlog
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.modules.auth import router as auth_router
from backend.modules.bookmarks import router as bookmarks_router
from backend.modules.core.config import Settings, get_settings
from backend.modules.core.database import Database, get_database
from backend.modules.core.exceptions import register_exception_handlers
from backend.modules.core.logging import RequestIdMiddleware, setup_logging
from backend.modules.core.redis import RedisClient, get_redis
from backend.modules.core.response import ApiResponse, BaseResponse
from backend.modules.dashboard import router as dashboard_router
from backend.modules.history import router as history_router
from backend.modules.profile import router as profile_router
from backend.modules.questions import router as questions_router
from backend.modules.questions import sync_questions_index
from backend.modules.search import MeilisearchClient, SearchIndexer, get_search_client

logger = structlog.get_logger(__name__)


def _build_lifespan(settings: Settings):
    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        setup_logging(settings)
        db = Database(settings)
        redis_client = RedisClient(settings)
        search_client = MeilisearchClient(settings)
        await db.open()
        await search_client.open()
        if settings.meilisearch_sync_on_startup:
            try:
                await sync_questions_index(
                    db,
                    SearchIndexer(search_client),
                    settings.meilisearch_questions_index,
                )
            except Exception as exc:
                logger.warning("questions_search_sync_failed", error=str(exc))
        try:
            yield
        finally:
            await search_client.close()
            await redis_client.close()
            await db.close()

    return lifespan


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or get_settings()
    app = FastAPI(
        title=active_settings.app_name,
        debug=active_settings.app_debug,
        lifespan=_build_lifespan(active_settings),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[active_settings.frontend_url],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestIdMiddleware)
    register_exception_handlers(app)
    app.include_router(auth_router)
    app.include_router(bookmarks_router)
    app.include_router(dashboard_router)
    app.include_router(history_router)
    app.include_router(profile_router)
    app.include_router(questions_router)

    @app.get("/health", response_model=BaseResponse[dict[str, Any]], tags=["system"])
    async def health(
        db: Annotated[Database, Depends(get_database)],
        redis_client: Annotated[RedisClient, Depends(get_redis)],
        search_client: Annotated[MeilisearchClient, Depends(get_search_client)],
    ) -> JSONResponse:
        db_health = await db.health()
        redis_ok = await redis_client.ping()
        search_health = await search_client.health()
        payload_data: dict[str, Any] = {
            "status": (
                "healthy" if db_health["ok"] and redis_ok and search_health["ok"] else "unhealthy"
            ),
            "env": active_settings.app_env,
            "database": db_health,
            "redis": {"ok": redis_ok},
            "meilisearch": search_health,
        }
        if db_health["ok"] and redis_ok and search_health["ok"]:
            return ApiResponse.ok(data=payload_data, message="healthy")

        return ApiResponse.send(503, data=payload_data, message="unhealthy")

    return app


app = create_app()

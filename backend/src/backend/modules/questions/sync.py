import time
from collections.abc import AsyncIterator
from typing import Any

import structlog

from backend.modules.core.database import Database
from backend.modules.questions.repository import QuestionRepository
from backend.modules.search import SearchIndexer

logger = structlog.get_logger(__name__)

SEARCHABLE_ATTRIBUTES = ["statement_md"]
FILTERABLE_ATTRIBUTES = ["exams", "years", "topics", "difficulty"]
SORTABLE_ATTRIBUTES = ["q_no"]
RANKING_RULES = ["sort", "words", "typo", "proximity", "attribute", "exactness"]
MAX_TOTAL_HITS = 10000
DEFAULT_BATCH_SIZE = 500


async def _iter_question_batches(
    repo: QuestionRepository,
    batch_size: int,
) -> AsyncIterator[list[dict[str, Any]]]:
    after_q_no = 0
    while True:
        batch = await repo.get_sync_rows_batch(after_q_no=after_q_no, limit=batch_size)
        if not batch:
            break
        yield batch
        after_q_no = int(batch[-1]["q_no"])
        if len(batch) < batch_size:
            break


async def sync_questions_index(
    db: Database,
    indexer: SearchIndexer,
    index_name: str,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict[str, int]:
    started = time.perf_counter()
    await indexer.ensure_index(
        index_name,
        primary_key="id",
        searchable_attributes=SEARCHABLE_ATTRIBUTES,
        filterable_attributes=FILTERABLE_ATTRIBUTES,
        sortable_attributes=SORTABLE_ATTRIBUTES,
        ranking_rules=RANKING_RULES,
        max_total_hits=MAX_TOTAL_HITS,
    )
    repo = QuestionRepository(db)
    stats = await indexer.sync_batches(
        index_name,
        _iter_question_batches(repo, batch_size),
        primary_key="id",
        delete_batch_size=batch_size,
    )
    duration_ms = round((time.perf_counter() - started) * 1000, 1)
    logger.info(
        "questions_search_synced",
        index=index_name,
        upserted=stats["upserted"],
        deleted=stats["deleted"],
        batch_size=batch_size,
        duration_ms=duration_ms,
    )
    return stats

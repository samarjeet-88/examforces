import re
import time
from collections.abc import Mapping, Sequence
from contextlib import asynccontextmanager
from typing import Any, Literal, cast

import psycopg
from psycopg import AsyncConnection, errors
from pydantic import BaseModel

from backend.modules.core.database.database import Database
from backend.modules.core.exceptions import (
    AppError,
    ConstraintError,
    DatabaseUnavailableError,
    DuplicateError,
    InvalidReferenceError,
    QueryTimeoutError,
)
from backend.modules.core.logging import BaseLogger

QueryParams = Sequence[Any] | Mapping[str, Any]
FetchMode = Literal["none", "one", "all", "value"]

_FORMAT_PLACEHOLDER_RE = re.compile(r"\{[a-zA-Z_0-9]*\}")
_SQL_STRING_LITERAL_RE = re.compile(r"'(?:''|[^'])*'")


def _strip_sql_literals(query: str) -> str:
    return _SQL_STRING_LITERAL_RE.sub("''", query)


def _derive_query_name(query: str, explicit_name: str | None) -> str:
    if explicit_name:
        return explicit_name
    collapsed = " ".join(query.strip().split())
    return collapsed[:64] if collapsed else "unnamed_query"


def validate_parameterized_query(query: str, params: QueryParams | None) -> None:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query must be a non-empty string.")
    stripped = _strip_sql_literals(query)
    if _FORMAT_PLACEHOLDER_RE.search(stripped):
        raise ValueError(
            "SQL query appears to contain Python format placeholders ({...}). "
            "Use parameterized placeholders (%s or %(name)s) and pass params separately."
        )
    if params is not None and not isinstance(params, (Sequence, Mapping)):
        raise ValueError("Query params must be a sequence or mapping.")
    if isinstance(params, (str, bytes)):
        raise ValueError("Query params must not be a raw string or bytes; pass a tuple/list/dict.")


def translate_psycopg_error(exc: psycopg.Error) -> AppError:
    if isinstance(exc, errors.UniqueViolation):
        return DuplicateError("A record with the same unique value already exists.")
    if isinstance(exc, errors.ForeignKeyViolation):
        return InvalidReferenceError("Referenced record does not exist.")
    if isinstance(exc, errors.CheckViolation):
        return ConstraintError("Database constraint check failed.")
    if isinstance(exc, errors.QueryCanceled):
        return QueryTimeoutError("Database query exceeded the statement timeout.")
    if isinstance(exc, psycopg.OperationalError):
        return DatabaseUnavailableError("Database operation failed due to connection error.")
    return DatabaseUnavailableError("Unexpected database error occurred.")


class BaseRepository(BaseLogger):
    def __init__(self, db: Database) -> None:
        self._db = db

    @asynccontextmanager
    async def _use_conn(self, conn: AsyncConnection[dict[str, Any]] | None):
        if conn is not None:
            yield conn
            return
        async with self._db.transaction() as tx_conn:
            yield tx_conn

    def _log_query(self, query_name: str, duration_ms: float) -> None:
        threshold = self._db.settings.db_slow_query_threshold_ms
        if duration_ms > threshold:
            self.log.warning(
                "slow_query",
                query_name=query_name,
                duration_ms=round(duration_ms, 2),
                threshold_ms=threshold,
            )
        else:
            self.log.debug(
                "query_executed",
                query_name=query_name,
                duration_ms=round(duration_ms, 2),
            )

    @staticmethod
    def _validate_row[M: BaseModel](
        row: dict[str, Any] | None,
        model: type[M] | None,
    ) -> M | dict[str, Any] | None:
        if row is None or model is None:
            return row
        return model.model_validate(row)

    @staticmethod
    def _validate_rows[M: BaseModel](
        rows: list[dict[str, Any]],
        model: type[M] | None,
    ) -> list[M] | list[dict[str, Any]]:
        if model is None:
            return rows
        return [model.model_validate(row) for row in rows]

    async def run[M: BaseModel](
        self,
        query: str,
        params: QueryParams | Sequence[QueryParams] | None = None,
        *,
        fetch: FetchMode | None = None,
        many: bool = False,
        model: type[M] | None = None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
        query_name: str | None = None,
    ) -> Any:
        if many and fetch not in (None, "none"):
            raise ValueError("Cannot use many=True with fetch mode other than 'none'.")
        if many:
            validate_parameterized_query(query, None)
            params_seq = cast(Sequence[QueryParams], params or ())
            if not params_seq:
                return 0
        else:
            validate_parameterized_query(query, cast(QueryParams | None, params))

        name = _derive_query_name(query, query_name)
        start = time.perf_counter()
        try:
            async with self._use_conn(conn) as active_conn, active_conn.cursor() as cur:
                if many:
                    await cur.executemany(query, cast(Sequence[QueryParams], params))
                    return cur.rowcount

                await cur.execute(query, cast(QueryParams | None, params))
                mode = fetch or ("all" if cur.description is not None else "none")
                if mode == "one":
                    return self._validate_row(await cur.fetchone(), model)
                if mode == "all":
                    return self._validate_rows(await cur.fetchall(), model)
                if mode == "value":
                    row = await cur.fetchone()
                    return None if row is None else next(iter(row.values()))
                return cur.rowcount
        except psycopg.Error as exc:
            raise translate_psycopg_error(exc) from exc
        finally:
            self._log_query(name, (time.perf_counter() - start) * 1000)

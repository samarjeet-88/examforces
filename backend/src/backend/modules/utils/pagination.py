from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query

from backend.modules.core.response import PaginatedResponse


@dataclass(frozen=True)
class PaginationParams:
    limit: int
    offset: int


def get_pagination_params(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PaginationParams:
    return PaginationParams(limit=limit, offset=offset)


PaginationDep = Annotated[PaginationParams, Depends(get_pagination_params)]


def paginate_response[T](
    items: list[T],
    *,
    total: int,
    params: PaginationParams,
    message: str = "OK",
) -> PaginatedResponse[T]:
    return PaginatedResponse.create(
        items=items,
        total=total,
        limit=params.limit,
        offset=params.offset,
        message=message,
    )

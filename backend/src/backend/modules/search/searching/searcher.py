from typing import Any

from backend.modules.search.client import MeilisearchClient


def escape_filter_value(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


class SearchSearcher:
    def __init__(self, client: MeilisearchClient) -> None:
        self._client = client

    async def search_ids(
        self,
        index_name: str,
        *,
        query: str | None = None,
        filter_expr: str | None = None,
        sort: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[str], int]:
        body: dict[str, Any] = {
            "q": query.strip() if query else "",
            "limit": limit,
            "offset": offset,
            "attributesToRetrieve": ["id"],
        }
        if filter_expr:
            body["filter"] = filter_expr
        if sort:
            body["sort"] = sort

        res = await self._client.request(
            "POST",
            f"/indexes/{index_name}/search",
            json=body,
        )
        res.raise_for_status()
        payload = res.json()
        hits = payload.get("hits", [])
        ids = [str(hit["id"]) for hit in hits if hit.get("id") is not None]
        total = int(payload.get("estimatedTotalHits", len(ids)))
        return ids, total

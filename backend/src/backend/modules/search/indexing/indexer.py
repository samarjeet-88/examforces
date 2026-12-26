from collections.abc import AsyncIterator
from typing import Any

from backend.modules.core.logging import BaseLogger
from backend.modules.search.client import MeilisearchClient


class SearchIndexer(BaseLogger):
    def __init__(self, client: MeilisearchClient) -> None:
        self._client = client

    async def ensure_index(
        self,
        index_name: str,
        *,
        primary_key: str = "id",
        searchable_attributes: list[str] | None = None,
        filterable_attributes: list[str] | None = None,
        sortable_attributes: list[str] | None = None,
        ranking_rules: list[str] | None = None,
        max_total_hits: int | None = None,
    ) -> None:
        get_res = await self._client.request("GET", f"/indexes/{index_name}")
        if get_res.status_code == 404:
            create_res = await self._client.request(
                "POST",
                "/indexes",
                json={"uid": index_name, "primaryKey": primary_key},
            )
            create_res.raise_for_status()
            await self._client.wait_for_task(int(create_res.json()["taskUid"]))
        else:
            get_res.raise_for_status()

        settings: dict[str, Any] = {}
        if searchable_attributes is not None:
            settings["searchableAttributes"] = searchable_attributes
        if filterable_attributes is not None:
            settings["filterableAttributes"] = filterable_attributes
        if sortable_attributes is not None:
            settings["sortableAttributes"] = sortable_attributes
        if ranking_rules is not None:
            settings["rankingRules"] = ranking_rules
        if max_total_hits is not None:
            settings["pagination"] = {"maxTotalHits": max_total_hits}

        if settings:
            patch_res = await self._client.request(
                "PATCH",
                f"/indexes/{index_name}/settings",
                json=settings,
            )
            patch_res.raise_for_status()
            await self._client.wait_for_task(int(patch_res.json()["taskUid"]))

    async def list_document_ids(
        self,
        index_name: str,
        *,
        batch_size: int = 1000,
    ) -> set[str]:
        ids: set[str] = set()
        offset = 0
        while True:
            res = await self._client.request(
                "GET",
                f"/indexes/{index_name}/documents",
                params={"fields": "id", "limit": batch_size, "offset": offset},
            )
            res.raise_for_status()
            body = res.json()
            results = body.get("results", [])
            for item in results:
                doc_id = item.get("id")
                if doc_id is not None:
                    ids.add(str(doc_id))
            total = int(body.get("total", len(ids)))
            offset += len(results)
            if not results or offset >= total:
                break
        return ids

    async def upsert_documents(
        self,
        index_name: str,
        documents: list[dict[str, Any]],
        *,
        primary_key: str = "id",
    ) -> None:
        if not documents:
            return
        res = await self._client.request(
            "POST",
            f"/indexes/{index_name}/documents",
            params={"primaryKey": primary_key},
            json=documents,
        )
        res.raise_for_status()
        await self._client.wait_for_task(int(res.json()["taskUid"]))

    async def delete_documents(self, index_name: str, ids: list[str]) -> None:
        if not ids:
            return
        res = await self._client.request(
            "POST",
            f"/indexes/{index_name}/documents/delete-batch",
            json=ids,
        )
        res.raise_for_status()
        await self._client.wait_for_task(int(res.json()["taskUid"]))

    async def sync_documents(
        self,
        index_name: str,
        documents: list[dict[str, Any]],
        *,
        primary_key: str = "id",
        batch_size: int = 500,
    ) -> dict[str, int]:
        async def _iter_batches() -> AsyncIterator[list[dict[str, Any]]]:
            for start in range(0, len(documents), batch_size):
                yield documents[start : start + batch_size]

        return await self.sync_batches(
            index_name,
            _iter_batches(),
            primary_key=primary_key,
            delete_batch_size=batch_size,
        )

    async def sync_batches(
        self,
        index_name: str,
        batches: AsyncIterator[list[dict[str, Any]]],
        *,
        primary_key: str = "id",
        delete_batch_size: int = 500,
    ) -> dict[str, int]:
        existing_ids = await self.list_document_ids(index_name)
        incoming_ids: set[str] = set()
        upserted = 0
        async for batch in batches:
            if not batch:
                continue
            for doc in batch:
                incoming_ids.add(str(doc[primary_key]))
            await self.upsert_documents(index_name, batch, primary_key=primary_key)
            upserted += len(batch)

        stale_ids = sorted(existing_ids - incoming_ids)
        for start in range(0, len(stale_ids), delete_batch_size):
            await self.delete_documents(index_name, stale_ids[start : start + delete_batch_size])
        return {"upserted": upserted, "deleted": len(stale_ids)}

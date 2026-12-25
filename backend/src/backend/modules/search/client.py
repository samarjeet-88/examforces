import asyncio
from typing import Any

import httpx

from backend.modules.core.config import Settings
from backend.modules.core.logging import BaseLogger


class MeilisearchError(RuntimeError):
    pass


class MeilisearchClient(BaseLogger):
    _instance: MeilisearchClient | None = None

    def __new__(cls, settings: Settings | None = None) -> MeilisearchClient:
        if cls._instance is None:
            if settings is None:
                raise ValueError("Settings required to initialize MeilisearchClient.")
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, settings: Settings | None = None) -> None:
        if self._initialized:
            return
        if settings is None:
            raise ValueError("Settings required to initialize MeilisearchClient.")
        self._url = settings.meilisearch_url.rstrip("/")
        self._master_key = settings.meilisearch_master_key
        self._client: httpx.AsyncClient | None = None
        self._initialized = True

    @classmethod
    def reset_instance(cls) -> None:
        cls._instance = None

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self._master_key:
            headers["Authorization"] = f"Bearer {self._master_key}"
        return headers

    async def open(self) -> None:
        if self._client is not None:
            return
        self._client = httpx.AsyncClient(
            base_url=self._url,
            headers=self._headers(),
            timeout=httpx.Timeout(10.0),
        )
        self.log.info("meilisearch_client_opened", url=self._url)

    async def close(self) -> None:
        if self._client is None:
            return
        await self._client.aclose()
        self._client = None
        self.log.info("meilisearch_client_closed")

    def _require_client(self) -> httpx.AsyncClient:
        if self._client is None:
            raise MeilisearchError("MeilisearchClient is not open.")
        return self._client

    async def request(
        self,
        method: str,
        path: str,
        *,
        json: Any = None,
        params: dict[str, Any] | None = None,
    ) -> httpx.Response:
        client = self._require_client()
        return await client.request(method, path, json=json, params=params)

    async def health(self) -> dict[str, Any]:
        try:
            res = await self.request("GET", "/health")
            return {"ok": res.status_code == 200, "status_code": res.status_code}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    async def wait_for_task(
        self,
        task_uid: int,
        *,
        timeout_sec: float = 30.0,
        poll_interval_sec: float = 0.05,
    ) -> dict[str, Any]:
        loop = asyncio.get_running_loop()
        deadline = loop.time() + timeout_sec
        while True:
            res = await self.request("GET", f"/tasks/{task_uid}")
            res.raise_for_status()
            payload = res.json()
            status = payload.get("status")
            if status == "succeeded":
                return payload
            if status in ("failed", "canceled"):
                raise MeilisearchError(f"Meilisearch task {task_uid} {status}: {payload}")
            if loop.time() >= deadline:
                raise MeilisearchError(f"Timed out waiting for Meilisearch task {task_uid}")
            await asyncio.sleep(poll_interval_sec)


def get_search_client() -> MeilisearchClient:
    return MeilisearchClient()

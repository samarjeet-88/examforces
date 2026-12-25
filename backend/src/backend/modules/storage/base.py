import hashlib
from abc import ABC, abstractmethod


class BaseStorage(ABC):
    provider_name: str

    @staticmethod
    def generate_key(*parts: str, hash_length: int = 4) -> str:
        logical_path = "/".join(part.strip("/") for part in parts if part and part.strip("/"))
        if not logical_path:
            raise ValueError("Storage key path must not be empty.")
        prefix = hashlib.sha256(logical_path.encode("utf-8")).hexdigest()[:hash_length]
        if "/" not in logical_path:
            return f"{prefix}-{logical_path}"
        parent, filename = logical_path.rsplit("/", 1)
        return f"{parent}/{prefix}-{filename}"

    @abstractmethod
    def upload(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        raise NotImplementedError

    @abstractmethod
    def get(self, key: str) -> bytes:
        raise NotImplementedError

    @abstractmethod
    def delete(self, key: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def exists(self, key: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_url(self, key: str, expires_in_sec: int = 3600) -> str:
        raise NotImplementedError

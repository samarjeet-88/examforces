from backend.modules.core.config import Settings
from backend.modules.storage.base import BaseStorage
from backend.modules.storage.s3_storage import S3Storage


def create_storage(settings: Settings) -> BaseStorage:
    if settings.storage_provider == "s3":
        return S3Storage(settings)
    raise ValueError(f"Unsupported storage provider: {settings.storage_provider}")

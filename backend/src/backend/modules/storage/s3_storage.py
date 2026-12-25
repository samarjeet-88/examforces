from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from backend.modules.core.config import Settings
from backend.modules.core.logging import BaseLogger
from backend.modules.storage.base import BaseStorage


class S3Storage(BaseStorage, BaseLogger):
    provider_name = "s3"

    def __init__(self, settings: Settings, client: Any | None = None) -> None:
        self._bucket = settings.aws_s3_bucket
        if not self._bucket:
            raise ValueError("AWS_S3_BUCKET must be configured for S3Storage.")
        self._client = client or boto3.client(
            "s3",
            region_name=settings.aws_region,
            endpoint_url=f"https://s3.{settings.aws_region}.amazonaws.com",
            config=Config(signature_version="s3v4", s3={"addressing_style": "virtual"}),
            aws_access_key_id=settings.aws_access_key_id or None,
            aws_secret_access_key=settings.aws_secret_access_key or None,
        )

    def upload(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        normalized_key = key.lstrip("/")
        self._client.put_object(
            Bucket=self._bucket,
            Key=normalized_key,
            Body=data,
            ContentType=content_type,
        )
        self.log.info(
            "storage_uploaded",
            provider=self.provider_name,
            key=normalized_key,
            size_bytes=len(data),
        )
        return normalized_key

    def get(self, key: str) -> bytes:
        normalized_key = key.lstrip("/")
        response = self._client.get_object(Bucket=self._bucket, Key=normalized_key)
        return response["Body"].read()

    def delete(self, key: str) -> None:
        normalized_key = key.lstrip("/")
        self._client.delete_object(Bucket=self._bucket, Key=normalized_key)
        self.log.info("storage_deleted", provider=self.provider_name, key=normalized_key)

    def exists(self, key: str) -> bool:
        normalized_key = key.lstrip("/")
        try:
            self._client.head_object(Bucket=self._bucket, Key=normalized_key)
            return True
        except ClientError as exc:
            error_code = str(exc.response.get("Error", {}).get("Code", ""))
            if error_code in {"404", "NoSuchKey", "NotFound"}:
                return False
            raise

    def get_url(self, key: str, expires_in_sec: int = 3600) -> str:
        normalized_key = key.lstrip("/")
        return self._client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": normalized_key},
            ExpiresIn=expires_in_sec,
        )

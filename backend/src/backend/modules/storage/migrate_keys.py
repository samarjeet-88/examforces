import argparse
import asyncio
import hashlib
import re

import boto3

from backend.modules.core.config import get_settings
from backend.modules.core.database import BaseRepository, Database

_OLD_KEY_RE = re.compile(r"^([0-9a-f]{4})/(.+)$")


def to_new_key(old_key: str) -> str:
    match = _OLD_KEY_RE.match(old_key)
    if not match:
        return old_key
    _, logical_path = match.groups()
    prefix = hashlib.sha256(logical_path.encode("utf-8")).hexdigest()[:4]
    if "/" not in logical_path:
        return f"{prefix}-{logical_path}"
    parent, filename = logical_path.rsplit("/", 1)
    return f"{parent}/{prefix}-{filename}"


def _list_old_keys(s3_client, bucket: str) -> list[tuple[str, int]]:
    items: list[tuple[str, int]] = []
    paginator = s3_client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            if _OLD_KEY_RE.match(key):
                items.append((key, int(obj["Size"])))
    return items


async def _run(apply_changes: bool, delete_old: bool) -> None:
    settings = get_settings()
    s3_client = boto3.client(
        "s3",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id or None,
        aws_secret_access_key=settings.aws_secret_access_key or None,
    )
    bucket = settings.aws_s3_bucket
    old_items = _list_old_keys(s3_client, bucket)
    mappings = [(old_key, to_new_key(old_key), size) for old_key, size in old_items]

    print(f"Found {len(mappings)} S3 object(s) to migrate:")
    for old_key, new_key, size in mappings:
        print(f"  {old_key} -> {new_key} ({size} bytes)")

    if not apply_changes and not delete_old:
        print("Dry run only. Re-run with --apply to copy and update DB.")
        return

    if apply_changes:
        for old_key, new_key, expected_size in mappings:
            head = s3_client.head_object(Bucket=bucket, Key=old_key)
            copy_source = {"Bucket": bucket, "Key": old_key}
            s3_client.copy_object(
                Bucket=bucket,
                Key=new_key,
                CopySource=copy_source,
                ContentType=head.get("ContentType", "application/octet-stream"),
                MetadataDirective="REPLACE",
            )
            new_head = s3_client.head_object(Bucket=bucket, Key=new_key)
            if int(new_head["ContentLength"]) != expected_size:
                raise RuntimeError(f"Size mismatch after copying {old_key} -> {new_key}")

        db = Database(settings)
        await db.open()
        repo = BaseRepository(db)
        try:
            async with db.transaction() as conn:
                for old_key, new_key, _ in mappings:
                    await repo.run(
                        "UPDATE exam_papers SET pdf_storage_key = %s WHERE pdf_storage_key = %s",
                        (new_key, old_key),
                        conn=conn,
                    )
                    await repo.run(
                        "UPDATE exam_papers SET answer_key_storage_key = %s WHERE answer_key_storage_key = %s",
                        (new_key, old_key),
                        conn=conn,
                    )
                    await repo.run(
                        "UPDATE question_assets SET storage_key = %s WHERE storage_key = %s",
                        (new_key, old_key),
                        conn=conn,
                    )
        finally:
            await db.close()
        print("Copied all objects, verified sizes, and updated Postgres.")

    if delete_old:
        for old_key, new_key, _ in mappings:
            s3_client.head_object(Bucket=bucket, Key=new_key)
            s3_client.delete_object(Bucket=bucket, Key=old_key)
        print(f"Deleted {len(mappings)} old hash-prefixed object(s).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Migrate S3 keys to exam/paper/year/<hash>-file")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--delete-old", action="store_true")
    args = parser.parse_args()
    asyncio.run(_run(args.apply, args.delete_old))


if __name__ == "__main__":
    main()

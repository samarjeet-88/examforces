import secrets
from typing import Any
from uuid import UUID

from backend.modules.auth.validators import build_full_name
from backend.modules.core.database import Database
from backend.modules.core.exceptions import NotFoundError, ValidationFailedError
from backend.modules.core.logging import BaseLogger
from backend.modules.profile.repository import ProfileRepository
from backend.modules.profile.schemas import ProfileOut, UpdateProfileRequest
from backend.modules.profile.validators import validate_avatar_upload
from backend.modules.storage import BaseStorage


class ProfileService(BaseLogger):
    def __init__(
        self,
        *,
        db: Database,
        repo: ProfileRepository,
        storage: BaseStorage | None,
    ) -> None:
        self._db = db
        self._repo = repo
        self._storage = storage

    def _build_profile_out(self, row: dict[str, Any]) -> ProfileOut:
        avatar_key = row.get("avatar_storage_key")
        avatar_url: str | None = None
        if avatar_key and self._storage is not None:
            try:
                avatar_url = self._storage.get_url(str(avatar_key))
            except Exception as exc:
                self.log.warning("avatar_url_sign_failed", key=str(avatar_key), error=str(exc))
        return ProfileOut(
            id=row["id"],
            full_name=str(row["full_name"]),
            email=str(row["email"]),
            role=str(row["role"]),
            country=str(row["country"]),
            preferred_exams=list(row["preferred_exams"] or []),
            avatar_url=avatar_url,
            current_streak=int(row.get("current_streak") or 0),
            created_at=row["created_at"],
        )

    def _require_storage(self) -> BaseStorage:
        if self._storage is None:
            raise ValidationFailedError("Storage is not configured for avatar uploads.")
        return self._storage

    async def get_profile(self, user_id: UUID) -> ProfileOut:
        row = await self._repo.get_profile_row(user_id)
        if row is None:
            raise NotFoundError("User not found.")
        return self._build_profile_out(row)

    async def update_profile(self, user_id: UUID, payload: UpdateProfileRequest) -> ProfileOut:
        full_name = build_full_name(payload.first_name, payload.middle_name, payload.last_name)
        async with self._db.transaction() as conn:
            valid_codes = await self._repo.get_active_exam_codes(
                payload.preferred_exams,
                conn=conn,
            )
            unsupported = sorted(set(payload.preferred_exams) - valid_codes)
            if unsupported:
                raise ValidationFailedError(
                    "One or more preferred exams are not currently supported.",
                    details={"unsupported_exams": unsupported},
                )
            row = await self._repo.update_profile(
                user_id=user_id,
                full_name=full_name,
                country=payload.country,
                preferred_exams=payload.preferred_exams,
                conn=conn,
            )
        if row is None:
            raise NotFoundError("User not found.")
        return self._build_profile_out(row)

    async def upload_avatar(
        self,
        *,
        user_id: UUID,
        data: bytes,
        content_type: str | None,
    ) -> ProfileOut:
        normalized_type, ext = validate_avatar_upload(data, content_type)
        storage = self._require_storage()
        existing = await self._repo.get_profile_row(user_id)
        if existing is None:
            raise NotFoundError("User not found.")
        old_key = existing.get("avatar_storage_key")

        filename = f"{secrets.token_hex(4)}.{ext}"
        key = storage.generate_key("avatars", str(user_id), filename)
        storage.upload(key, data, content_type=normalized_type)

        try:
            updated = await self._repo.set_avatar_key(user_id=user_id, avatar_storage_key=key)
        except Exception:
            try:
                storage.delete(key)
            except Exception as cleanup_exc:
                self.log.warning("avatar_cleanup_failed", key=key, error=str(cleanup_exc))
            raise

        if old_key and old_key != key:
            try:
                storage.delete(str(old_key))
            except Exception as exc:
                self.log.warning("old_avatar_delete_failed", key=str(old_key), error=str(exc))

        if updated is None:
            raise NotFoundError("User not found.")
        return self._build_profile_out(updated)

    async def delete_avatar(self, user_id: UUID) -> ProfileOut:
        existing = await self._repo.get_profile_row(user_id)
        if existing is None:
            raise NotFoundError("User not found.")
        old_key = existing.get("avatar_storage_key")
        updated = await self._repo.set_avatar_key(user_id=user_id, avatar_storage_key=None)
        if old_key and self._storage is not None:
            try:
                self._storage.delete(str(old_key))
            except Exception as exc:
                self.log.warning("avatar_delete_failed", key=str(old_key), error=str(exc))
        if updated is None:
            raise NotFoundError("User not found.")
        return self._build_profile_out(updated)

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from backend.modules.auth.validators import (
    normalize_country_code,
    normalize_non_empty,
    normalize_preferred_exams,
)


class UpdateProfileRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=2, max_length=100)
    preferred_exams: list[str] = Field(min_length=1)

    @field_validator("first_name", "last_name")
    @classmethod
    def _clean_required(cls, value: str, info) -> str:
        return normalize_non_empty(value, str(info.field_name))

    @field_validator("middle_name")
    @classmethod
    def _clean_optional(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None

    @field_validator("country")
    @classmethod
    def _clean_country(cls, value: str) -> str:
        return normalize_country_code(value)

    @field_validator("preferred_exams")
    @classmethod
    def _clean_exams(cls, value: list[str]) -> list[str]:
        return normalize_preferred_exams(value)


class ProfileOut(BaseModel):
    id: UUID
    full_name: str
    email: str
    role: str
    country: str
    preferred_exams: list[str]
    avatar_url: str | None = None
    current_streak: int = 0
    created_at: datetime

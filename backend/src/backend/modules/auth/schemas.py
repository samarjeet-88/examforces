from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

from backend.modules.auth.validators import (
    normalize_country_code,
    normalize_email,
    normalize_non_empty,
    normalize_preferred_exams,
    validate_password_strength,
    validate_passwords_match,
)


class RegisterRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=2, max_length=100)
    preferred_exams: list[str] = Field(min_length=1)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)

    @field_validator("first_name", "last_name")
    @classmethod
    def _clean_required(cls, value: str, info) -> str:
        return normalize_non_empty(value, str(info.field_name))

    @field_validator("country")
    @classmethod
    def _clean_country(cls, value: str) -> str:
        return normalize_country_code(value)

    @field_validator("middle_name")
    @classmethod
    def _clean_optional(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None

    @field_validator("email")
    @classmethod
    def _clean_email(cls, value: EmailStr) -> str:
        return normalize_email(str(value))

    @field_validator("password")
    @classmethod
    def _check_password(cls, value: str) -> str:
        return validate_password_strength(value)

    @field_validator("preferred_exams")
    @classmethod
    def _clean_exams(cls, value: list[str]) -> list[str]:
        return normalize_preferred_exams(value)

    @model_validator(mode="after")
    def _check_passwords_match(self) -> RegisterRequest:
        validate_passwords_match(self.password, self.confirm_password)
        return self


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def _clean_email(cls, value: EmailStr) -> str:
        return normalize_email(str(value))


class GoogleLoginRequest(BaseModel):
    id_token: str = Field(min_length=1)


class ExamTopicCount(BaseModel):
    slug: str
    name: str
    question_count: int


class ExamOut(BaseModel):
    id: UUID
    code: str
    name: str
    question_count: int = 0
    topics: list[ExamTopicCount] = Field(default_factory=list)


class ExamNotifyRequest(BaseModel):
    exam_code: str = Field(min_length=2, max_length=64)
    email: EmailStr

    @field_validator("exam_code")
    @classmethod
    def _clean_exam_code(cls, value: str) -> str:
        return value.strip().upper().replace("-", "_").replace(" ", "_")

    @field_validator("email")
    @classmethod
    def _clean_email(cls, value: EmailStr) -> str:
        return normalize_email(str(value))


class ExamNotifyOut(BaseModel):
    status: str


class UserOut(BaseModel):
    id: UUID
    full_name: str
    email: str
    role: str
    country: str
    preferred_exams: list[str]
    is_active: bool
    created_at: datetime


@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str
    refresh_expires_at: datetime


@dataclass(frozen=True)
class GoogleUserInfo:
    email: str
    first_name: str
    middle_name: str | None
    last_name: str

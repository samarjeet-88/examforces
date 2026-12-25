from uuid import UUID

import pytest
from pydantic import ValidationError

from backend.modules.auth.schemas import RegisterRequest
from backend.modules.auth.security import PasswordHasher, TokenManager
from backend.modules.auth.validators import (
    build_full_name,
    normalize_country_code,
    normalize_preferred_exams,
)
from backend.modules.core.config import Settings
from backend.modules.core.exceptions import UnauthorizedError


def test_build_full_name_handles_optional_middle_name() -> None:
    assert build_full_name("Samar", None, "Choudhary") == "Samar Choudhary"
    assert build_full_name("Samar", "   ", "Choudhary") == "Samar Choudhary"
    assert build_full_name("Samar", "Singh", "Choudhary") == "Samar Singh Choudhary"


def test_normalize_preferred_exams() -> None:
    assert normalize_preferred_exams(["gate da", "GATE-DA", "cat"]) == ["GATE_DA", "CAT"]
    with pytest.raises(ValueError, match="at least one"):
        normalize_preferred_exams(["   "])


def test_normalize_country_code() -> None:
    assert normalize_country_code("India") == "IN"
    assert normalize_country_code("in") == "IN"
    assert normalize_country_code("United States") == "US"
    with pytest.raises(ValueError, match="Invalid country"):
        normalize_country_code("Narnia")


def test_register_request_validation() -> None:
    valid = RegisterRequest(
        first_name="Asha",
        middle_name=None,
        last_name="Verma",
        country="India",
        preferred_exams=["gate da"],
        email="Asha@Example.com",
        password="Password1",
        confirm_password="Password1",
    )
    assert valid.email == "asha@example.com"
    assert valid.country == "IN"
    assert valid.preferred_exams == ["GATE_DA"]

    with pytest.raises(ValidationError, match="do not match"):
        RegisterRequest(
            first_name="Asha",
            last_name="Verma",
            country="India",
            preferred_exams=["GATE_DA"],
            email="asha@example.com",
            password="Password1",
            confirm_password="Password2",
        )

    with pytest.raises(ValidationError, match="uppercase"):
        RegisterRequest(
            first_name="Asha",
            last_name="Verma",
            country="India",
            preferred_exams=["GATE_DA"],
            email="asha@example.com",
            password="password1",
            confirm_password="password1",
        )


def test_password_hasher_roundtrip() -> None:
    hasher = PasswordHasher()
    hashed = hasher.hash("StrongPass1")
    assert hashed != "StrongPass1"
    assert hasher.verify("StrongPass1", hashed) is True
    assert hasher.verify("WrongPass1", hashed) is False


def test_token_manager_access_and_refresh() -> None:
    settings = Settings(_env_file=None, jwt_secret_key="a" * 32)
    manager = TokenManager(settings)
    user_id = UUID("01940000-0000-7000-8000-000000000099")

    access = manager.create_access_token(user_id=user_id, email="u@example.com", role="USER")
    assert manager.decode_access_token(access) == user_id

    other = TokenManager(Settings(_env_file=None, jwt_secret_key="b" * 32))
    with pytest.raises(UnauthorizedError):
        other.decode_access_token(access)

    raw, token_hash, expires_at = manager.create_refresh_token()
    assert raw != token_hash
    assert manager.hash_refresh_token(raw) == token_hash
    assert expires_at is not None

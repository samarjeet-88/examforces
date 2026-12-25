import re

import pycountry

_MIN_PASSWORD_LENGTH = 8
_UPPERCASE_RE = re.compile(r"[A-Z]")
_LOWERCASE_RE = re.compile(r"[a-z]")
_DIGIT_RE = re.compile(r"\d")


def normalize_email(email: str) -> str:
    return email.strip().lower()


def normalize_non_empty(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} must not be empty.")
    return cleaned


def build_full_name(first_name: str, middle_name: str | None, last_name: str) -> str:
    parts = [first_name.strip()]
    if middle_name and middle_name.strip():
        parts.append(middle_name.strip())
    parts.append(last_name.strip())
    return " ".join(parts)


def validate_password_strength(password: str) -> str:
    if len(password) < _MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {_MIN_PASSWORD_LENGTH} characters long.")
    if not _UPPERCASE_RE.search(password):
        raise ValueError("Password must contain at least one uppercase letter.")
    if not _LOWERCASE_RE.search(password):
        raise ValueError("Password must contain at least one lowercase letter.")
    if not _DIGIT_RE.search(password):
        raise ValueError("Password must contain at least one digit.")
    return password


def validate_passwords_match(password: str, confirm_password: str) -> None:
    if password != confirm_password:
        raise ValueError("Password and confirm_password do not match.")


def normalize_country_code(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("country must not be empty.")
    country = pycountry.countries.get(alpha_2=cleaned.upper())
    if country is None:
        try:
            country = pycountry.countries.lookup(cleaned)
        except LookupError as exc:
            raise ValueError(f"Invalid country: {value}") from exc
    return country.alpha_2


def normalize_preferred_exams(exams: list[str]) -> list[str]:
    normalized: list[str] = []
    seen: set[str] = set()
    for raw in exams:
        cleaned = raw.strip().upper().replace(" ", "_").replace("-", "_")
        if not cleaned:
            continue
        if cleaned not in seen:
            seen.add(cleaned)
            normalized.append(cleaned)
    if not normalized:
        raise ValueError("Select at least one preferred exam.")
    return normalized

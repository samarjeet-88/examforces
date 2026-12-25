import pytest

from backend.modules.core.exceptions import ValidationFailedError
from backend.modules.profile.validators import MAX_AVATAR_BYTES, validate_avatar_upload

VALID_PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
VALID_JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 16
VALID_WEBP = b"RIFF\x24\x00\x00\x00WEBP" + b"\x00" * 16


def test_validate_avatar_accepts_valid_images() -> None:
    assert validate_avatar_upload(VALID_PNG, "image/png") == ("image/png", "png")
    assert validate_avatar_upload(VALID_JPEG, "image/jpeg") == ("image/jpeg", "jpg")
    assert validate_avatar_upload(VALID_WEBP, "image/webp") == ("image/webp", "webp")


def test_validate_avatar_rejects_disallowed_mime() -> None:
    with pytest.raises(ValidationFailedError):
        validate_avatar_upload(b"<svg></svg>", "image/svg+xml")


def test_validate_avatar_rejects_empty_file() -> None:
    with pytest.raises(ValidationFailedError):
        validate_avatar_upload(b"", "image/png")


def test_validate_avatar_rejects_spoofed_magic_bytes() -> None:
    with pytest.raises(ValidationFailedError):
        validate_avatar_upload(b"MZnot-really-a-png", "image/png")


def test_validate_avatar_rejects_oversized_file() -> None:
    too_big = VALID_PNG + b"\x00" * (MAX_AVATAR_BYTES + 1)
    with pytest.raises(ValidationFailedError):
        validate_avatar_upload(too_big, "image/png")

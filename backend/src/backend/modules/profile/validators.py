from backend.modules.core.exceptions import ValidationFailedError

MAX_AVATAR_BYTES = 2 * 1024 * 1024

ALLOWED_AVATAR_TYPES: dict[str, str] = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/webp": "webp",
}


def _matches_magic_bytes(data: bytes, content_type: str) -> bool:
    if content_type == "image/png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if content_type == "image/jpeg":
        return data.startswith(b"\xff\xd8\xff")
    if content_type == "image/webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return False


def validate_avatar_upload(data: bytes, content_type: str | None) -> tuple[str, str]:
    normalized_type = (content_type or "").split(";", 1)[0].strip().lower()
    if normalized_type not in ALLOWED_AVATAR_TYPES:
        raise ValidationFailedError(
            "Invalid file type. Only PNG, JPEG, and WEBP images are allowed."
        )
    if not data:
        raise ValidationFailedError("Uploaded file is empty.")
    if len(data) > MAX_AVATAR_BYTES:
        raise ValidationFailedError("Profile photo must be 2 MB or smaller.")
    if not _matches_magic_bytes(data, normalized_type):
        raise ValidationFailedError("File contents do not match the declared image type.")
    return normalized_type, ALLOWED_AVATAR_TYPES[normalized_type]

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import jwt
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from backend.modules.auth.schemas import GoogleUserInfo
from backend.modules.auth.validators import normalize_email
from backend.modules.core.config import Settings
from backend.modules.core.exceptions import UnauthorizedError
from backend.modules.core.logging import BaseLogger


class PasswordHasher:
    def __init__(self) -> None:
        self._hasher = PasswordHash((Argon2Hasher(),))

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
        return self._hasher.verify(password, password_hash)


class TokenManager:
    def __init__(self, settings: Settings) -> None:
        self._secret_key = settings.jwt_secret_key
        self._algorithm = settings.jwt_algorithm
        self._access_ttl = timedelta(minutes=settings.access_token_expire_minutes)
        self._refresh_ttl = timedelta(days=settings.refresh_token_expire_days)

    def create_access_token(self, user_id: UUID, email: str, role: str) -> str:
        now = datetime.now(UTC)
        payload: dict[str, Any] = {
            "sub": str(user_id),
            "email": email,
            "role": role,
            "type": "access",
            "iat": now,
            "exp": now + self._access_ttl,
        }
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

    # second try doubt?????
    def decode_access_token(self, token: str) -> UUID:
        try:
            payload = jwt.decode(token, self._secret_key, algorithms=[self._algorithm])
        except jwt.PyJWTError as exc:
            raise UnauthorizedError("Invalid or expired access token.") from exc
        if payload.get("type") != "access" or not payload.get("sub"):
            raise UnauthorizedError("Invalid or expired access token.")
        try:
            return UUID(str(payload["sub"]))
        except ValueError as exc:
            raise UnauthorizedError("Invalid or expired access token.") from exc

    def create_refresh_token(self) -> tuple[str, str, datetime]:
        raw_token = secrets.token_urlsafe(48)
        token_hash = self.hash_refresh_token(raw_token)
        expires_at = datetime.now(UTC) + self._refresh_ttl
        return raw_token, token_hash, expires_at

    @staticmethod
    def hash_refresh_token(raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


class GoogleTokenVerifier(BaseLogger):
    def __init__(self, settings: Settings) -> None:
        self._client_id = settings.google_client_id

    def verify(self, token: str) -> GoogleUserInfo:
        if not self._client_id:
            raise UnauthorizedError("Google sign-in is not configured on the server.")
        try:
            claims = google_id_token.verify_oauth2_token(
                token,
                google_requests.Request(),
                self._client_id,
            )
        except Exception as exc:
            self.log.warning("google_id_token_verify_failed", error=str(exc))
            raise UnauthorizedError("Invalid Google ID token.") from exc

        email = claims.get("email")
        if not email or not claims.get("email_verified"):
            raise UnauthorizedError("Google account email is missing or not verified.")

        given_name = str(claims.get("given_name") or "").strip()
        family_name = str(claims.get("family_name") or "").strip()
        name_parts = given_name.split()
        first_name = name_parts[0] if name_parts else ""
        middle_name = " ".join(name_parts[1:]) if len(name_parts) > 1 else None
        return GoogleUserInfo(
            email=normalize_email(str(email)),
            first_name=first_name,
            middle_name=middle_name,
            last_name=family_name,
        )

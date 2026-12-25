from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.auth.repository import AuthRepository
from backend.modules.auth.schemas import (
    ExamNotifyOut,
    ExamNotifyRequest,
    ExamOut,
    GoogleLoginRequest,
    LoginRequest,
    RegisterRequest,
    TokenPair,
    UserOut,
)
from backend.modules.auth.security import GoogleTokenVerifier, PasswordHasher, TokenManager
from backend.modules.auth.validators import build_full_name
from backend.modules.core.database import Database
from backend.modules.core.exceptions import UnauthorizedError, ValidationFailedError
from backend.modules.core.logging import BaseLogger


class AuthService(BaseLogger):
    def __init__(
        self,
        *,
        db: Database,
        repo: AuthRepository,
        hasher: PasswordHasher,
        tokens: TokenManager,
        google_verifier: GoogleTokenVerifier,
    ) -> None:
        self._db = db
        self._repo = repo
        self._hasher = hasher
        self._tokens = tokens
        self._google_verifier = google_verifier

    async def _issue_token_pair(
        self,
        *,
        user_id: UUID,
        email: str,
        role: str,
        conn: AsyncConnection[dict[str, Any]],
    ) -> TokenPair:
        access_token = self._tokens.create_access_token(user_id=user_id, email=email, role=role)
        refresh_token, token_hash, expires_at = self._tokens.create_refresh_token()
        await self._repo.insert_refresh_token(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            conn=conn,
        )
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            refresh_expires_at=expires_at,
        )

    async def list_supported_exams(self) -> list[ExamOut]:
        return await self._repo.get_active_exams()

    async def subscribe_exam_waitlist(self, payload: ExamNotifyRequest) -> ExamNotifyOut:
        created = await self._repo.subscribe_exam_waitlist(
            exam_code=payload.exam_code,
            email=payload.email,
        )
        return ExamNotifyOut(status="subscribed" if created else "already_subscribed")

    async def register(self, payload: RegisterRequest) -> tuple[UserOut, TokenPair]:
        full_name = build_full_name(payload.first_name, payload.middle_name, payload.last_name)
        password_hash = self._hasher.hash(payload.password)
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
            user = await self._repo.create_user(
                full_name=full_name,
                email=payload.email,
                password_hash=password_hash,
                country=payload.country,
                preferred_exams=payload.preferred_exams,
                role_name="USER",
                conn=conn,
            )
            tokens = await self._issue_token_pair(
                user_id=user.id,
                email=user.email,
                role=user.role,
                conn=conn,
            )
        self.log.info("user_registered", user_id=str(user.id))
        return user, tokens

    async def login(self, payload: LoginRequest) -> tuple[UserOut, TokenPair]:
        row = await self._repo.get_user_by_email_with_password(payload.email)
        if row is None or not row["password_hash"]:
            raise UnauthorizedError("Invalid email or password.")
        if not self._hasher.verify(payload.password, row["password_hash"]):
            raise UnauthorizedError("Invalid email or password.")
        if not row["is_active"]:
            raise UnauthorizedError("User account is disabled.")

        user = UserOut.model_validate(row)
        async with self._db.transaction() as conn:
            tokens = await self._issue_token_pair(
                user_id=user.id,
                email=user.email,
                role=user.role,
                conn=conn,
            )
        self.log.info("user_logged_in", user_id=str(user.id))
        return user, tokens

    async def google_login(self, payload: GoogleLoginRequest) -> tuple[UserOut, TokenPair]:
        google_user = self._google_verifier.verify(payload.id_token)
        row = await self._repo.get_user_by_email_with_password(google_user.email)
        if row is None:
            raise UnauthorizedError(
                "Account not registered. Please complete registration.",
                code="user_not_registered",
                details={
                    "email": google_user.email,
                    "first_name": google_user.first_name,
                    "middle_name": google_user.middle_name,
                    "last_name": google_user.last_name,
                },
            )
        if not row["is_active"]:
            raise UnauthorizedError("User account is disabled.")

        user = UserOut.model_validate(row)
        async with self._db.transaction() as conn:
            tokens = await self._issue_token_pair(
                user_id=user.id,
                email=user.email,
                role=user.role,
                conn=conn,
            )
        self.log.info("user_google_logged_in", user_id=str(user.id))
        return user, tokens

    async def refresh(self, raw_refresh_token: str | None) -> tuple[UserOut, TokenPair]:
        if not raw_refresh_token:
            raise UnauthorizedError("Missing refresh token.")
        token_hash = self._tokens.hash_refresh_token(raw_refresh_token)
        async with self._db.transaction() as conn:
            user_id = await self._repo.consume_refresh_token(token_hash, conn=conn)
            if user_id is None:
                raise UnauthorizedError("Invalid or expired refresh token.")
            user = await self._repo.get_user_by_id(user_id, conn=conn)
            if user is None or not user.is_active:
                raise UnauthorizedError("User account not found or disabled.")
            tokens = await self._issue_token_pair(
                user_id=user.id,
                email=user.email,
                role=user.role,
                conn=conn,
            )
        self.log.info("token_refreshed", user_id=str(user.id))
        return user, tokens

    async def logout(self, raw_refresh_token: str | None) -> None:
        if not raw_refresh_token:
            return
        token_hash = self._tokens.hash_refresh_token(raw_refresh_token)
        await self._repo.delete_refresh_token(token_hash)

    async def get_current_user(self, access_token: str | None) -> UserOut:
        if not access_token:
            raise UnauthorizedError("Authentication required.")
        user_id = self._tokens.decode_access_token(access_token)
        user = await self._repo.get_user_by_id(user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("User account not found or disabled.")
        return user

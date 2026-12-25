from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from backend.modules.auth.cookies import (
    ACCESS_COOKIE_NAME,
    REFRESH_COOKIE_NAME,
    clear_auth_cookies,
    set_auth_cookies,
)
from backend.modules.auth.repository import AuthRepository
from backend.modules.auth.schemas import (
    ExamNotifyOut,
    ExamNotifyRequest,
    ExamOut,
    GoogleLoginRequest,
    LoginRequest,
    RegisterRequest,
    UserOut,
)
from backend.modules.auth.security import GoogleTokenVerifier, PasswordHasher, TokenManager
from backend.modules.auth.service import AuthService
from backend.modules.core.config import Settings, get_settings
from backend.modules.core.database import Database, get_database
from backend.modules.core.response import ApiResponse, BaseResponse

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(
    db: Annotated[Database, Depends(get_database)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthService:
    return AuthService(
        db=db,
        repo=AuthRepository(db),
        hasher=PasswordHasher(),
        tokens=TokenManager(settings),
        google_verifier=GoogleTokenVerifier(settings),
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


async def get_current_user(request: Request, service: AuthServiceDep) -> UserOut:
    return await service.get_current_user(request.cookies.get(ACCESS_COOKIE_NAME))


CurrentUserDep = Annotated[UserOut, Depends(get_current_user)]


@router.get("/exams", response_model=BaseResponse[list[ExamOut]])
async def list_exams(service: AuthServiceDep) -> JSONResponse:
    exams = await service.list_supported_exams()
    return ApiResponse.ok(data=[exam.model_dump(mode="json") for exam in exams], message="OK")


@router.post("/exams/notify", response_model=BaseResponse[ExamNotifyOut], status_code=201)
async def notify_exam(payload: ExamNotifyRequest, service: AuthServiceDep) -> JSONResponse:
    result = await service.subscribe_exam_waitlist(payload)
    if result.status == "already_subscribed":
        return ApiResponse.ok(
            data=result.model_dump(mode="json"),
            message="You're already on the list for this exam.",
        )
    return ApiResponse.created(
        data=result.model_dump(mode="json"),
        message="Thanks. We'll email you once, when it's ready.",
    )


@router.post("/register", response_model=BaseResponse[UserOut], status_code=201)
async def register(
    payload: RegisterRequest,
    service: AuthServiceDep,
    settings: SettingsDep,
) -> JSONResponse:
    user, tokens = await service.register(payload)
    response = ApiResponse.created(data=user.model_dump(mode="json"), message="Registered")
    set_auth_cookies(response, tokens, settings)
    return response


@router.post("/login", response_model=BaseResponse[UserOut])
async def login(
    payload: LoginRequest,
    service: AuthServiceDep,
    settings: SettingsDep,
) -> JSONResponse:
    user, tokens = await service.login(payload)
    response = ApiResponse.ok(data=user.model_dump(mode="json"), message="Logged in")
    set_auth_cookies(response, tokens, settings)
    return response


@router.post("/google", response_model=BaseResponse[UserOut])
async def google_login(
    payload: GoogleLoginRequest,
    service: AuthServiceDep,
    settings: SettingsDep,
) -> JSONResponse:
    user, tokens = await service.google_login(payload)
    response = ApiResponse.ok(data=user.model_dump(mode="json"), message="Logged in with Google")
    set_auth_cookies(response, tokens, settings)
    return response


@router.post("/refresh", response_model=BaseResponse[UserOut])
async def refresh(
    request: Request,
    service: AuthServiceDep,
    settings: SettingsDep,
) -> JSONResponse:
    user, tokens = await service.refresh(request.cookies.get(REFRESH_COOKIE_NAME))
    response = ApiResponse.ok(data=user.model_dump(mode="json"), message="Token refreshed")
    set_auth_cookies(response, tokens, settings)
    return response


@router.post("/logout", response_model=BaseResponse[None])
async def logout(
    request: Request,
    service: AuthServiceDep,
    settings: SettingsDep,
) -> JSONResponse:
    await service.logout(request.cookies.get(REFRESH_COOKIE_NAME))
    response = ApiResponse.ok(data=None, message="Logged out")
    clear_auth_cookies(response, settings)
    return response


@router.get("/me", response_model=BaseResponse[UserOut])
async def me(current_user: CurrentUserDep) -> JSONResponse:
    return ApiResponse.ok(data=current_user.model_dump(mode="json"), message="OK")

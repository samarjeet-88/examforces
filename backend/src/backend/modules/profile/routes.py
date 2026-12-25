from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import JSONResponse

from backend.modules.auth.routes import CurrentUserDep
from backend.modules.core.config import Settings, get_settings
from backend.modules.core.database import Database, get_database
from backend.modules.core.response import ApiResponse, BaseResponse
from backend.modules.profile.repository import ProfileRepository
from backend.modules.profile.schemas import ProfileOut, UpdateProfileRequest
from backend.modules.profile.service import ProfileService
from backend.modules.storage import BaseStorage, create_storage

router = APIRouter(prefix="/profile", tags=["profile"])


def _get_optional_storage(settings: Settings) -> BaseStorage | None:
    if not settings.aws_s3_bucket:
        return None
    return create_storage(settings)


def get_profile_service(
    db: Annotated[Database, Depends(get_database)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> ProfileService:
    return ProfileService(
        db=db,
        repo=ProfileRepository(db),
        storage=_get_optional_storage(settings),
    )


ProfileServiceDep = Annotated[ProfileService, Depends(get_profile_service)]


@router.get("", response_model=BaseResponse[ProfileOut])
async def get_profile(
    current_user: CurrentUserDep,
    service: ProfileServiceDep,
) -> JSONResponse:
    profile = await service.get_profile(current_user.id)
    return ApiResponse.ok(data=profile.model_dump(mode="json"), message="OK")


@router.patch("", response_model=BaseResponse[ProfileOut])
async def update_profile(
    payload: UpdateProfileRequest,
    current_user: CurrentUserDep,
    service: ProfileServiceDep,
) -> JSONResponse:
    profile = await service.update_profile(current_user.id, payload)
    return ApiResponse.ok(data=profile.model_dump(mode="json"), message="Profile updated")


@router.post("/avatar", response_model=BaseResponse[ProfileOut])
async def upload_avatar(
    current_user: CurrentUserDep,
    service: ProfileServiceDep,
    file: Annotated[UploadFile, File()],
) -> JSONResponse:
    data = await file.read()
    profile = await service.upload_avatar(
        user_id=current_user.id,
        data=data,
        content_type=file.content_type,
    )
    return ApiResponse.ok(data=profile.model_dump(mode="json"), message="Profile photo updated")


@router.delete("/avatar", response_model=BaseResponse[ProfileOut])
async def delete_avatar(
    current_user: CurrentUserDep,
    service: ProfileServiceDep,
) -> JSONResponse:
    profile = await service.delete_avatar(current_user.id)
    return ApiResponse.ok(data=profile.model_dump(mode="json"), message="Profile photo removed")

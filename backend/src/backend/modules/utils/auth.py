from typing import Annotated

from fastapi import Depends, Request

from backend.modules.auth.cookies import ACCESS_COOKIE_NAME
from backend.modules.auth.routes import AuthServiceDep, CurrentUserDep
from backend.modules.auth.schemas import UserOut
from backend.modules.core.exceptions import ForbiddenError, UnauthorizedError


async def require_admin(current_user: CurrentUserDep) -> UserOut:
    if current_user.role != "ADMIN":
        raise ForbiddenError("Admin access required.")
    return current_user


async def get_optional_user(request: Request, service: AuthServiceDep) -> UserOut | None:
    token = request.cookies.get(ACCESS_COOKIE_NAME)
    if not token:
        return None
    try:
        return await service.get_current_user(token)
    except UnauthorizedError:
        return None


AdminUserDep = Annotated[UserOut, Depends(require_admin)]
OptionalUserDep = Annotated[UserOut | None, Depends(get_optional_user)]

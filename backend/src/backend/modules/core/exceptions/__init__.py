from backend.modules.core.exceptions.exceptions import (
    AppError,
    ConstraintError,
    DatabaseUnavailableError,
    DuplicateError,
    ForbiddenError,
    InvalidReferenceError,
    NotFoundError,
    QueryTimeoutError,
    UnauthorizedError,
    ValidationFailedError,
    register_exception_handlers,
)

__all__ = [
    "AppError",
    "ConstraintError",
    "DatabaseUnavailableError",
    "DuplicateError",
    "ForbiddenError",
    "InvalidReferenceError",
    "NotFoundError",
    "QueryTimeoutError",
    "UnauthorizedError",
    "ValidationFailedError",
    "register_exception_handlers",
]

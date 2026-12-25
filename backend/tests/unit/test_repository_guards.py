import psycopg
import pytest
from psycopg import errors

from backend.modules.core.database import translate_psycopg_error, validate_parameterized_query
from backend.modules.core.exceptions import (
    ConstraintError,
    DatabaseUnavailableError,
    DuplicateError,
    InvalidReferenceError,
    QueryTimeoutError,
)


def test_validate_parameterized_query_accepts_valid_sql() -> None:
    validate_parameterized_query("SELECT id FROM users WHERE id = %s", (1,))
    validate_parameterized_query("SELECT id FROM users WHERE id = %(id)s", {"id": 1})
    validate_parameterized_query("SELECT '{1,2,3}'::int[]", None)


def test_validate_parameterized_query_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError, match="non-empty"):
        validate_parameterized_query("   ", None)
    with pytest.raises(ValueError, match="format placeholders"):
        validate_parameterized_query("SELECT * FROM users WHERE id = {user_id}", None)
    with pytest.raises(ValueError, match="format placeholders"):
        validate_parameterized_query("SELECT * FROM users WHERE id = {}", None)
    with pytest.raises(ValueError, match="raw string"):
        validate_parameterized_query("SELECT id FROM users WHERE id = %s", "1")


def test_translate_psycopg_error_mapping() -> None:
    assert isinstance(translate_psycopg_error(errors.UniqueViolation()), DuplicateError)
    assert isinstance(translate_psycopg_error(errors.ForeignKeyViolation()), InvalidReferenceError)
    assert isinstance(translate_psycopg_error(errors.CheckViolation()), ConstraintError)
    assert isinstance(translate_psycopg_error(errors.QueryCanceled()), QueryTimeoutError)
    assert isinstance(
        translate_psycopg_error(psycopg.OperationalError("down")), DatabaseUnavailableError
    )

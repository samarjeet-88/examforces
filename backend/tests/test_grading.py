import pytest

from backend.modules.core.exceptions import ValidationFailedError
from backend.modules.questions.service import grade_attempt


def test_grade_mcq_correct_and_incorrect() -> None:
    q = {
        "type": "MCQ",
        "marks": 2.0,
        "negative_marks": 0.67,
        "key_status": "normal",
        "options": [
            {"label": "A", "is_correct": False},
            {"label": "B", "is_correct": True},
        ],
    }
    ok, awarded, correct = grade_attempt(q, {"option": "B"})
    assert ok is True
    assert awarded == 2.0
    assert correct == {"option": "B"}

    ok, awarded, _ = grade_attempt(q, {"option": "A"})
    assert ok is False
    assert awarded == -0.67


def test_grade_msq_exact_match_no_negative() -> None:
    q = {
        "type": "MSQ",
        "marks": 2.0,
        "negative_marks": 0.0,
        "key_status": "normal",
        "options": [
            {"label": "A", "is_correct": True},
            {"label": "B", "is_correct": False},
            {"label": "C", "is_correct": True},
        ],
    }
    assert grade_attempt(q, {"options": ["C", "A"]})[:2] == (True, 2.0)
    assert grade_attempt(q, {"options": ["A"]})[:2] == (False, 0.0)


def test_grade_nat_range_and_invalid() -> None:
    q = {
        "type": "NAT",
        "marks": 1.0,
        "negative_marks": 0.0,
        "key_status": "normal",
        "nat_min": 14.0,
        "nat_max": 14.5,
    }
    assert grade_attempt(q, {"value": 14.25})[:2] == (True, 1.0)
    assert grade_attempt(q, {"value": 15.0})[:2] == (False, 0.0)
    with pytest.raises(ValidationFailedError):
        grade_attempt(q, {"value": "abc"})

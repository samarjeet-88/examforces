from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.modules.pipeline.schemas import ExtractedFigure, ExtractedOption, ExtractedQuestion
from backend.modules.pipeline.validator import QuestionValidator


def _sample_mcq(**overrides) -> ExtractedQuestion:
    data = {
        "question_number": 1,
        "type": "MCQ",
        "marks": Decimal("1"),
        "negative_marks": Decimal("0.33"),
        "statement_md": r"Let $X \sim \mathcal{N}(0, 1)$. Find $P(X > 1.96)$.",
        "options": [
            ExtractedOption(label="A", text_md=r"$0.025$"),
            ExtractedOption(label="B", text_md=r"$0.05$"),
            ExtractedOption(label="C", text_md=r"$0.95$"),
            ExtractedOption(label="D", text_md=r"$0.975$"),
        ],
    }
    data.update(overrides)
    return ExtractedQuestion(**data)


def test_validator_accepts_valid_latex_question() -> None:
    validator = QuestionValidator()
    result = validator.validate(_sample_mcq())
    assert result.is_valid is True
    assert result.errors == []
    assert len(result.text_hash) == 64


def test_validator_catches_unicode_and_unbalanced_delimiters() -> None:
    validator = QuestionValidator()
    bad = _sample_mcq(statement_md="If ∀ x, $x^2 + 1 = 0")
    result = validator.validate(bad)
    assert result.is_valid is False
    assert any("Unicode" in err for err in result.errors)
    assert any("inline math" in err for err in result.errors)


def test_validator_catches_mismatched_env_and_missing_figure() -> None:
    validator = QuestionValidator()
    bad = _sample_mcq(
        statement_md=r"Consider $$\begin{bmatrix} 1 & 2 \end{cases}$$ and ![graph](figure:1)",
    )
    result = validator.validate(bad)
    assert result.is_valid is False
    assert any("environments" in err for err in result.errors)
    assert any("Figure placeholders" in err for err in result.errors)


def test_validator_checks_option_counts() -> None:
    validator = QuestionValidator()
    bad_nat = ExtractedQuestion(
        question_number=2,
        type="NAT",
        marks=Decimal("2"),
        statement_md=r"Compute $\int_0^1 x\,dx$.",
        options=[ExtractedOption(label="A", text_md="1")],
    )
    result = validator.validate(bad_nat)
    assert result.is_valid is False
    assert any("NAT must have 0 options" in err for err in result.errors)


def test_figure_bbox_validation() -> None:
    fig = ExtractedFigure(figure_id=1, bbox=[100, 200, 500, 800], alt_text="A binary tree.")
    assert fig.bbox == [100, 200, 500, 800]

    with pytest.raises(ValidationError):
        ExtractedFigure(figure_id=1, bbox=[500, 200, 100, 800], alt_text="Invalid.")
    with pytest.raises(ValidationError):
        ExtractedFigure(figure_id=1, bbox=[0, 0, 1200, 500], alt_text="Out of range.")


def test_validator_checks_solution_md_latex() -> None:
    validator = QuestionValidator()
    bad = _sample_mcq(solution_md="Therefore, √4 = $2")
    result = validator.validate(bad)
    assert result.is_valid is False
    assert any("Unicode" in err for err in result.errors)
    assert any("inline math" in err for err in result.errors)


def test_schema_accepts_valid_markdown_table() -> None:
    table_stmt = (
        "Match the following:\n\n"
        "| Column 1 | Column 2 |\n"
        "| :--- | :--- |\n"
        "| (p) PCA | (i) $\\lvert x \\rvert$ |\n"
        "| (q) Naive Bayes | (ii) $P(A \\mid B)$ |\n"
        "| (r) Logistic Regression | (iii) Discriminative |"
    )
    q = _sample_mcq(statement_md=table_stmt)
    assert "| :--- | :--- |" in q.statement_md


def test_schema_rejects_inline_table_separator() -> None:
    bad_stmt = "Consider the array | 60 | 70 | | :---: | :---: | The minimum swaps is ___."
    with pytest.raises(ValidationError, match="own line"):
        _sample_mcq(statement_md=bad_stmt)

    with pytest.raises(ValidationError, match="own line"):
        ExtractedOption(label="A", text_md="Header | A | B | | --- | --- |")


def test_schema_rejects_inconsistent_table_columns() -> None:
    bad_stmt = "| Raider |\n| --- | --- | --- |\n| 1 | Arjun | 200 |"
    with pytest.raises(ValidationError, match="inconsistent column counts"):
        _sample_mcq(statement_md=bad_stmt)


def test_validator_handles_escaped_dollar_inside_inline_math() -> None:
    validator = QuestionValidator()
    q = _sample_mcq(statement_md=r"The end marker $\$$ and operator $\#$ are used.")
    result = validator.validate(q)
    assert result.is_valid is True
    assert result.errors == []

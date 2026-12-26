import re
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator

QuestionType = Literal["MCQ", "MSQ", "NAT", "TITA"]
KeyStatus = Literal["normal", "dropped", "marks_to_all"]
Difficulty = Literal["easy", "medium", "hard"]

_FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
_TABLE_SEP_TOKEN_RE = re.compile(r"\|?\s*:?-{3,}:?\s*\|")
_TABLE_SEP_LINE_RE = re.compile(r"^\|?(?:\s*:?-{3,}:?\s*\|)+\s*(?::?-{3,}:?\s*\|?)?$")


def _split_table_cells(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith(r"\|"):
        stripped = stripped[:-1]
    cells: list[str] = []
    current: list[str] = []
    escaped = False
    for ch in stripped:
        if escaped:
            current.append(ch)
            escaped = False
            continue
        if ch == "\\":
            current.append(ch)
            escaped = True
            continue
        if ch == "|":
            cells.append("".join(current))
            current = []
            continue
        current.append(ch)
    cells.append("".join(current))
    return cells


def _validate_markdown_tables(value: str) -> str:
    cleaned = _FENCED_CODE_RE.sub("", value)
    lines = cleaned.splitlines()
    block: list[str] = []

    def check_block(table_lines: list[str]) -> None:
        if len(table_lines) < 2:
            return
        sep_idx = next(
            (idx for idx, line in enumerate(table_lines) if _TABLE_SEP_LINE_RE.match(line.strip())),
            None,
        )
        if sep_idx is None:
            return
        counts = [len(_split_table_cells(line)) for line in table_lines]
        if len(set(counts)) > 1:
            raise ValueError(f"Markdown table has inconsistent column counts: {counts}.")

    for line in lines:
        stripped = line.strip()
        if _TABLE_SEP_TOKEN_RE.search(stripped) and not _TABLE_SEP_LINE_RE.match(stripped):
            raise ValueError("Markdown table separator must be on its own line.")
        if stripped.startswith("|"):
            block.append(line)
        else:
            if block:
                check_block(block)
                block = []
    if block:
        check_block(block)
    return value


class ExtractedOption(BaseModel):
    label: str = Field(min_length=1, max_length=4)
    text_md: str = Field(min_length=1)

    @field_validator("label")
    @classmethod
    def normalize_label(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("text_md")
    @classmethod
    def validate_text_md_tables(cls, value: str) -> str:
        return _validate_markdown_tables(value)


class ExtractedFigure(BaseModel):
    figure_id: int = Field(ge=1)
    bbox: list[int] = Field(min_length=4, max_length=4)
    alt_text: str = Field(min_length=1)
    target: Literal["statement", "option"] = "statement"
    option_label: str | None = None

    @field_validator("bbox")
    @classmethod
    def validate_bbox(cls, value: list[int]) -> list[int]:
        ymin, xmin, ymax, xmax = value
        if not all(0 <= coord <= 1000 for coord in value):
            raise ValueError("bbox coordinates must be between 0 and 1000.")
        if ymin >= ymax or xmin >= xmax:
            raise ValueError("bbox must satisfy ymin < ymax and xmin < xmax.")
        return value


class ExtractedQuestion(BaseModel):
    question_number: int = Field(ge=1)
    section: str | None = None
    type: QuestionType
    marks: Decimal = Field(ge=0)
    negative_marks: Decimal = Field(default=Decimal("0"), ge=0)
    statement_md: str = Field(min_length=1)
    options: list[ExtractedOption] = Field(default_factory=list)
    figures: list[ExtractedFigure] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)
    difficulty: Difficulty | None = None
    solution_md: str | None = None
    transcription_notes: list[str] = Field(default_factory=list)

    @field_validator("statement_md")
    @classmethod
    def validate_statement_md_tables(cls, value: str) -> str:
        return _validate_markdown_tables(value)


class AnswerKeyEntry(BaseModel):
    question_number: int = Field(ge=1)
    question_type: QuestionType
    section: str | None = None
    marks: Decimal | None = Field(default=None, ge=0)
    key_status: KeyStatus = "normal"
    correct_labels: list[str] = Field(default_factory=list)
    nat_min: Decimal | None = None
    nat_max: Decimal | None = None


class ValidationResult(BaseModel):
    is_valid: bool
    errors: list[str] = Field(default_factory=list)
    text_hash: str
    content_hash: str


class QuestionCrop(BaseModel):
    model_config = {"arbitrary_types_allowed": True}

    question_number: int = Field(ge=1)
    section: str | None = None
    page_number: int = Field(ge=0)
    rect_coords: tuple[float, float, float, float]
    png_bytes: bytes
    width: int = Field(ge=1)
    height: int = Field(ge=1)
    text_layer: str = ""

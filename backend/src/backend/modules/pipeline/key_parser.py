import re
from decimal import Decimal
from pathlib import Path

import pdfplumber

from backend.modules.pipeline.schemas import AnswerKeyEntry, QuestionType

_NAT_RANGE_RE = re.compile(r"(-?\d+(?:\.\d+)?)\s*(?:to|TO|-|–)\s*(-?\d+(?:\.\d+)?)")
_SINGLE_NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?$")
_LABELS_RE = re.compile(r"[A-D]")


def parse_answer_key_row(row: list[str | None]) -> AnswerKeyEntry | None:
    cells = [cell.strip() for cell in row if cell and cell.strip()]
    if len(cells) < 4 or not cells[0].isdigit():
        return None

    question_number = int(cells[0])

    if len(cells) >= 6 and cells[2].upper() in {"MCQ", "MSQ", "NAT", "TITA"}:
        raw_type = cells[2].upper()
        section: str | None = cells[3] or None
        raw_key = cells[4]
        raw_marks = cells[5]
    elif len(cells) >= 5 and cells[1].upper() in {"MCQ", "MSQ", "NAT", "TITA"}:
        raw_type = cells[1].upper()
        section = cells[2] or None
        raw_key = cells[3]
        raw_marks = cells[4]
    elif cells[1].upper() in {"MCQ", "MSQ", "NAT", "TITA"}:
        raw_type = cells[1].upper()
        section = None
        raw_key = cells[2]
        raw_marks = cells[3]
    else:
        return None

    question_type: QuestionType = raw_type

    marks = Decimal(raw_marks) if _SINGLE_NUM_RE.match(raw_marks) else None
    upper_key = raw_key.upper()

    if "MTA" in upper_key or "MARKS TO ALL" in upper_key:
        return AnswerKeyEntry(
            question_number=question_number,
            question_type=question_type,
            section=section,
            marks=marks,
            key_status="marks_to_all",
        )
    if "DROP" in upper_key:
        return AnswerKeyEntry(
            question_number=question_number,
            question_type=question_type,
            section=section,
            marks=marks,
            key_status="dropped",
        )

    if question_type in {"NAT", "TITA"}:
        match = _NAT_RANGE_RE.search(raw_key)
        if match:
            return AnswerKeyEntry(
                question_number=question_number,
                question_type=question_type,
                section=section,
                marks=marks,
                nat_min=Decimal(match.group(1)),
                nat_max=Decimal(match.group(2)),
            )
        if _SINGLE_NUM_RE.match(raw_key):
            val = Decimal(raw_key)
            return AnswerKeyEntry(
                question_number=question_number,
                question_type=question_type,
                section=section,
                marks=marks,
                nat_min=val,
                nat_max=val,
            )
        return None

    labels = sorted(set(_LABELS_RE.findall(upper_key)))
    if not labels:
        return None
    return AnswerKeyEntry(
        question_number=question_number,
        question_type=question_type,
        section=section,
        marks=marks,
        correct_labels=labels,
    )


class AnswerKeyParser:
    def parse_pdf(self, pdf_path: Path) -> dict[int, AnswerKeyEntry]:
        entries: dict[int, AnswerKeyEntry] = {}
        with pdfplumber.open(str(pdf_path)) as pdf:
            for page in pdf.pages:
                for table in page.extract_tables() or []:
                    for row in table:
                        entry = parse_answer_key_row(row)
                        if entry is not None:
                            entries[entry.question_number] = entry
        return entries

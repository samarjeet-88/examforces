import re
from decimal import Decimal
from pathlib import Path

import pdfplumber

from backend.modules.pipeline.schemas import AnswerKeyEntry, QuestionType

_NAT_RANGE_RE = re.compile(r"(-?\d+(?:\.\d+)?)\s*(?:to|TO|-|–|:)\s*(-?\d+(?:\.\d+)?)")
_SINGLE_NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?$")
_LABELS_RE = re.compile(r"[A-D]")
_LINE_KEY_RE = re.compile(
    r"^\s*(\d{1,3})\s+\d+\s+(MCQ|MSQ|NAT|TITA)\s+([A-Z]{2}(?:-\d+)?)\s+(.+?)\s+(\d+(?:\.\d+)?)\s*$",
    re.IGNORECASE,
)


def normalize_section(section: str | None) -> str | None:
    if not section:
        return None
    cleaned = section.strip().upper()
    if cleaned.startswith("GA"):
        return "GA"
    if "-" in cleaned:
        return cleaned.split("-", 1)[0]
    return cleaned or None


def _build_entry(
    *,
    question_number: int,
    question_type: QuestionType,
    section: str | None,
    raw_key: str,
    raw_marks: str | None,
) -> AnswerKeyEntry | None:
    raw_key = raw_key.replace("\u2010", "-").replace("\u2212", "-").replace("\u2013", "-")
    marks = Decimal(raw_marks) if raw_marks and _SINGLE_NUM_RE.match(raw_marks) else None
    upper_key = raw_key.upper()
    norm_section = normalize_section(section)

    if "MTA" in upper_key or "MARKS TO ALL" in upper_key:
        return AnswerKeyEntry(
            question_number=question_number,
            question_type=question_type,
            section=norm_section,
            marks=marks,
            key_status="marks_to_all",
        )
    if "DROP" in upper_key:
        return AnswerKeyEntry(
            question_number=question_number,
            question_type=question_type,
            section=norm_section,
            marks=marks,
            key_status="dropped",
        )

    if question_type in {"NAT", "TITA"}:
        match = _NAT_RANGE_RE.search(raw_key)
        if match:
            return AnswerKeyEntry(
                question_number=question_number,
                question_type=question_type,
                section=norm_section,
                marks=marks,
                nat_min=Decimal(match.group(1)),
                nat_max=Decimal(match.group(2)),
            )
        if _SINGLE_NUM_RE.match(raw_key):
            val = Decimal(raw_key)
            return AnswerKeyEntry(
                question_number=question_number,
                question_type=question_type,
                section=norm_section,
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
        section=norm_section,
        marks=marks,
        correct_labels=labels,
    )


def _infer_type_from_key(raw_key: str) -> QuestionType:
    cleaned = raw_key.strip().replace("\u2010", "-").replace("\u2212", "-").replace("\u2013", "-")
    if _NAT_RANGE_RE.search(cleaned) or _SINGLE_NUM_RE.match(cleaned):
        return "NAT"
    labels = sorted(set(_LABELS_RE.findall(cleaned.upper())))
    if len(labels) > 1:
        return "MSQ"
    return "MCQ"


def parse_answer_key_row(row: list[str | None]) -> AnswerKeyEntry | None:
    cells = [cell.strip() for cell in row if cell and cell.strip()]
    if len(cells) < 4:
        return None

    if cells[0].isdigit():
        question_number = int(cells[0])
        if len(cells) >= 6 and cells[2].upper() in {"MCQ", "MSQ", "NAT", "TITA"}:
            raw_type = cells[2].upper()
            section: str | None = cells[3] or None
            raw_key = cells[4]
            raw_marks: str | None = cells[5]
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
        return _build_entry(
            question_number=question_number,
            question_type=raw_type,
            section=section,
            raw_key=raw_key,
            raw_marks=raw_marks,
        )

    if len(cells) == 4 and cells[1].isdigit() and cells[0].upper() in {"GA", "CS", "DA"}:
        section = cells[0].upper()
        question_number = int(cells[1])
        raw_key = cells[2]
        raw_marks = cells[3]
        inferred_type = _infer_type_from_key(raw_key)
        return _build_entry(
            question_number=question_number,
            question_type=inferred_type,
            section=section,
            raw_key=raw_key,
            raw_marks=raw_marks,
        )

    if len(cells) >= 5 and cells[1].isdigit() and cells[0].upper().isalpha():
        section = cells[0].upper()
        question_number = int(cells[1])
        raw_key = cells[2]
        inferred_type = _infer_type_from_key(raw_key)
        return _build_entry(
            question_number=question_number,
            question_type=inferred_type,
            section=section,
            raw_key=raw_key,
            raw_marks=None,
        )

    return None


def _parse_text_lines(text: str) -> list[AnswerKeyEntry]:
    entries: list[AnswerKeyEntry] = []
    for line in text.splitlines():
        match = _LINE_KEY_RE.match(line)
        if not match:
            continue
        q_num = int(match.group(1))
        raw_type: QuestionType = match.group(2).upper()
        section = match.group(3)
        raw_key = match.group(4).strip()
        raw_marks = match.group(5)
        entry = _build_entry(
            question_number=q_num,
            question_type=raw_type,
            section=section,
            raw_key=raw_key,
            raw_marks=raw_marks,
        )
        if entry is not None:
            entries.append(entry)
    return entries


class AnswerKeyParser:
    def parse_pdf_by_section(self, pdf_path: Path) -> dict[tuple[str | None, int], AnswerKeyEntry]:
        entries: dict[tuple[str | None, int], AnswerKeyEntry] = {}
        with pdfplumber.open(str(pdf_path)) as pdf:
            for page in pdf.pages:
                for table in page.extract_tables() or []:
                    for row in table:
                        entry = parse_answer_key_row(row)
                        if entry is not None:
                            entries[(entry.section, entry.question_number)] = entry
                        for cell in row:
                            if cell and "\n" in cell:
                                for line_entry in _parse_text_lines(cell):
                                    entries[(line_entry.section, line_entry.question_number)] = (
                                        line_entry
                                    )
                page_text = page.extract_text() or ""
                if not entries and page_text:
                    for line_entry in _parse_text_lines(page_text):
                        entries[(line_entry.section, line_entry.question_number)] = line_entry
        return entries

    def parse_pdf(self, pdf_path: Path) -> dict[int, AnswerKeyEntry]:
        by_section = self.parse_pdf_by_section(pdf_path)
        entries: dict[int, AnswerKeyEntry] = {}
        for (_section, q_num), entry in by_section.items():
            entries[q_num] = entry
        return entries

import re

from backend.modules.storage.base import BaseStorage

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _slugify(value: str) -> str:
    cleaned = _SLUG_RE.sub("-", value.strip().lower()).strip("-")
    if not cleaned:
        raise ValueError("Path segment must not be empty.")
    return cleaned


class StorageKeyBuilder:
    @staticmethod
    def paper_prefix(exam: str, paper: str, year: int, set_no: int | None = None) -> str:
        parts = [_slugify(exam), _slugify(paper), str(year)]
        if set_no is not None:
            parts.append(f"set-{set_no}")
        return "/".join(parts)

    @classmethod
    def paper_pdf(cls, exam: str, paper: str, year: int, set_no: int | None = None) -> str:
        return BaseStorage.generate_key(cls.paper_prefix(exam, paper, year, set_no), "paper.pdf")

    @classmethod
    def answer_key_pdf(cls, exam: str, paper: str, year: int, set_no: int | None = None) -> str:
        return BaseStorage.generate_key(
            cls.paper_prefix(exam, paper, year, set_no),
            "answer_key.pdf",
        )

    @classmethod
    def question_crop(
        cls,
        exam: str,
        paper: str,
        year: int,
        question_number: int,
        set_no: int | None = None,
    ) -> str:
        return BaseStorage.generate_key(
            cls.paper_prefix(exam, paper, year, set_no),
            "crops",
            f"q{question_number:02d}.png",
        )

    @classmethod
    def question_figure(
        cls,
        exam: str,
        paper: str,
        year: int,
        question_number: int,
        figure_id: int,
        set_no: int | None = None,
    ) -> str:
        return BaseStorage.generate_key(
            cls.paper_prefix(exam, paper, year, set_no),
            "figures",
            f"q{question_number:02d}-fig{figure_id}.png",
        )

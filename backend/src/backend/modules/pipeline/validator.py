import hashlib
import re

from backend.modules.pipeline.schemas import ExtractedQuestion, ValidationResult

_UNICODE_MATH_CHARS = frozenset("∀∃∧∨¬⇒⇔≤≥≠∑∫√πθ×÷²³∞∈∉⊆∪∩∅αβγδλμσ")
_FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
_FIGURE_PLACEHOLDER_RE = re.compile(r"!\[[^\]]*\]\(figure:(\d+)\)")
_BEGIN_ENV_RE = re.compile(r"\\begin\{([a-zA-Z*]+)\}")
_END_ENV_RE = re.compile(r"\\end\{([a-zA-Z*]+)\}")
_MULTI_SPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    return _MULTI_SPACE_RE.sub(" ", text.strip()).lower()


def compute_text_hash(question: ExtractedQuestion) -> str:
    parts = [normalize_text(question.statement_md)]
    for opt in sorted(question.options, key=lambda item: item.label):
        parts.append(f"{opt.label}:{normalize_text(opt.text_md)}")
    joined = "|".join(parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def compute_content_hash(question: ExtractedQuestion) -> str:
    payload = question.model_dump_json(exclude={"transcription_notes"})
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class QuestionValidator:
    def validate(self, question: ExtractedQuestion) -> ValidationResult:
        errors: list[str] = []

        if question.type in {"MCQ", "MSQ"} and len(question.options) != 4:
            errors.append(
                f"{question.type} must have exactly 4 options, got {len(question.options)}."
            )
        if question.type in {"NAT", "TITA"} and question.options:
            errors.append(f"{question.type} must have 0 options, got {len(question.options)}.")

        labels = [opt.label for opt in question.options]
        if len(labels) != len(set(labels)):
            errors.append("Duplicate option labels detected.")

        all_texts = [question.statement_md, *(opt.text_md for opt in question.options)]
        for text in all_texts:
            errors.extend(self._check_text(text))
        if question.solution_md:
            errors.extend(self._check_text(question.solution_md))

        referenced_ids = {
            int(match) for text in all_texts for match in _FIGURE_PLACEHOLDER_RE.findall(text)
        }
        registered_ids = {fig.figure_id for fig in question.figures}
        missing = sorted(referenced_ids - registered_ids)
        if missing:
            errors.append(f"Figure placeholders missing from figures list: {missing}.")

        return ValidationResult(
            is_valid=not errors,
            errors=errors,
            text_hash=compute_text_hash(question),
            content_hash=compute_content_hash(question),
        )

    def _check_text(self, text: str) -> list[str]:
        errors: list[str] = []

        if text.count("```") % 2 != 0:
            errors.append("Unclosed fenced code block detected.")

        without_code = _INLINE_CODE_RE.sub("", _FENCED_CODE_RE.sub("", text))

        bad_chars = sorted({ch for ch in without_code if ch in _UNICODE_MATH_CHARS})
        if bad_chars:
            errors.append(f"Unicode math characters found: {''.join(bad_chars)}.")

        single_dollar_text = without_code.replace("$$", "")
        if without_code.count("$$") % 2 != 0:
            errors.append("Unbalanced display math $$ delimiters.")
        if single_dollar_text.replace(r"\$", "").count("$") % 2 != 0:
            errors.append("Unbalanced inline math $ delimiters.")

        if self._has_unbalanced_braces(without_code):
            errors.append("Unbalanced curly braces in text/LaTeX.")

        begins = _BEGIN_ENV_RE.findall(without_code)
        ends = _END_ENV_RE.findall(without_code)
        if sorted(begins) != sorted(ends):
            errors.append(f"Mismatched LaTeX environments: begin={begins}, end={ends}.")

        return errors

    @staticmethod
    def _has_unbalanced_braces(text: str) -> bool:
        depth = 0
        escaped = False
        for ch in text:
            if escaped:
                escaped = False
                continue
            if ch == "\\":
                escaped = True
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    return True
        return depth != 0

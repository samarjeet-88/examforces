from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

from google.genai import errors as genai_errors

from backend.modules.core.config import Settings
from backend.modules.pipeline.extractor import GeminiExtractor
from backend.modules.pipeline.schemas import ExtractedOption, ExtractedQuestion, QuestionCrop


def _crop() -> QuestionCrop:
    return QuestionCrop(
        question_number=1,
        page_number=0,
        rect_coords=(0.0, 0.0, 100.0, 100.0),
        png_bytes=b"png",
        width=100,
        height=100,
        text_layer="Q.1 2 + 2 = ?",
    )


def _valid_json() -> str:
    q = ExtractedQuestion(
        question_number=1,
        type="MCQ",
        marks=Decimal("1"),
        statement_md="What is $2+2$?",
        options=[
            ExtractedOption(label="A", text_md="$3$"),
            ExtractedOption(label="B", text_md="$4$"),
            ExtractedOption(label="C", text_md="$5$"),
            ExtractedOption(label="D", text_md="$6$"),
        ],
    )
    return q.model_dump_json()


def test_probe_selects_first_working_model() -> None:
    settings = Settings(
        _env_file=None,
        gemini_api_key="fake",
        gemini_model="bad-model",
        gemini_fallback_models="good-model,backup-model",
    )
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        genai_errors.ServerError(503, {"error": {"message": "busy", "status": "UNAVAILABLE"}}),
        SimpleNamespace(text=_valid_json()),
    ]
    extractor = GeminiExtractor(settings, "sys", client=mock_client)
    chosen = extractor.probe_available_model(_crop())
    assert chosen == "good-model"
    assert extractor.model_name == "good-model"


def test_extract_falls_back_on_503() -> None:
    settings = Settings(
        _env_file=None,
        gemini_api_key="fake",
        gemini_model="busy-model",
        gemini_fallback_models="healthy-model",
    )
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        genai_errors.ServerError(503, {"error": {"message": "busy", "status": "UNAVAILABLE"}}),
        SimpleNamespace(text=_valid_json()),
    ]
    extractor = GeminiExtractor(settings, "sys", client=mock_client)
    parsed, _ = extractor.extract(_crop())
    assert parsed.question_number == 1
    assert extractor.model_name == "healthy-model"

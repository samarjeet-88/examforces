from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from backend.modules.core.config import Settings
from backend.modules.pipeline.embedder import GeminiEmbedder, build_embedding_text
from backend.modules.pipeline.schemas import ExtractedOption, ExtractedQuestion


def _question() -> ExtractedQuestion:
    return ExtractedQuestion(
        question_number=1,
        type="MCQ",
        marks=Decimal("1"),
        statement_md=r"Find $2 + 2$.",
        options=[
            ExtractedOption(label="A", text_md="$3$"),
            ExtractedOption(label="B", text_md="$4$"),
            ExtractedOption(label="C", text_md="$5$"),
            ExtractedOption(label="D", text_md="$6$"),
        ],
        topics=["prob-basics"],
    )


def test_build_embedding_text_includes_options_and_topics() -> None:
    text = build_embedding_text(_question())
    assert r"Find $2 + 2$." in text
    assert "B) $4$" in text
    assert "Topics: prob-basics" in text


def test_gemini_embedder_returns_768_dim_vector() -> None:
    settings = Settings(
        _env_file=None,
        gemini_api_key="fake-key",
        gemini_embedding_model="gemini-embedding-2",
        gemini_embedding_dim=768,
    )
    mock_client = MagicMock()
    mock_client.models.embed_content.return_value = SimpleNamespace(
        embeddings=[SimpleNamespace(values=[0.1] * 768)]
    )
    embedder = GeminiEmbedder(settings, client=mock_client)
    vector = embedder.embed(_question())
    assert len(vector) == 768
    assert embedder.model_name == "gemini-embedding-2"


def test_gemini_embedder_rejects_wrong_dim() -> None:
    settings = Settings(
        _env_file=None,
        gemini_api_key="fake-key",
        gemini_embedding_dim=768,
    )
    mock_client = MagicMock()
    mock_client.models.embed_content.return_value = SimpleNamespace(
        embeddings=[SimpleNamespace(values=[0.1] * 10)]
    )
    embedder = GeminiEmbedder(settings, client=mock_client)
    with pytest.raises(ValueError, match="Expected embedding dim 768"):
        embedder.embed(_question())

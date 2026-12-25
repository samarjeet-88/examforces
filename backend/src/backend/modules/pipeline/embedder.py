from typing import Any

from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from backend.modules.core.config import Settings
from backend.modules.core.logging import BaseLogger
from backend.modules.pipeline.schemas import ExtractedQuestion


def build_embedding_text(question: ExtractedQuestion) -> str:
    parts = [question.statement_md.strip()]
    for opt in sorted(question.options, key=lambda item: item.label):
        parts.append(f"{opt.label}) {opt.text_md.strip()}")
    if question.topics:
        parts.append(f"Topics: {', '.join(question.topics)}")
    return "\n".join(parts)


class GeminiEmbedder(BaseLogger):
    def __init__(self, settings: Settings, client: Any | None = None) -> None:
        if not client and not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY must be configured for GeminiEmbedder.")
        self._model = settings.gemini_embedding_model
        self._dim = settings.gemini_embedding_dim
        self._client = client or genai.Client(api_key=settings.gemini_api_key)

    @property
    def model_name(self) -> str:
        return self._model

    @retry(
        reraise=True,
        stop=stop_after_attempt(6),
        wait=wait_exponential(multiplier=2.0, min=4, max=60),
        retry=retry_if_exception_type(
            (TimeoutError, ConnectionError, RuntimeError, genai_errors.ServerError)
        ),
    )
    def embed(self, question: ExtractedQuestion) -> list[float]:
        text = build_embedding_text(question)
        response = self._client.models.embed_content(
            model=self._model,
            contents=text,
            config=types.EmbedContentConfig(output_dimensionality=self._dim),
        )
        embeddings = response.embeddings or []
        if not embeddings or not embeddings[0].values:
            raise RuntimeError(f"Empty embedding returned by {self._model}.")
        vector = [float(v) for v in embeddings[0].values]
        if len(vector) != self._dim:
            raise ValueError(f"Expected embedding dim {self._dim}, got {len(vector)}.")
        self.log.debug(
            "question_embedded",
            question_number=question.question_number,
            model=self._model,
            dim=len(vector),
        )
        return vector

from typing import Any

from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import ValidationError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from backend.modules.core.config import Settings
from backend.modules.core.logging import BaseLogger
from backend.modules.pipeline.schemas import ExtractedQuestion, QuestionCrop


def _is_transient_network_error(exc: BaseException) -> bool:
    name = type(exc).__name__.lower()
    return isinstance(exc, (TimeoutError, ConnectionError, OSError)) or any(
        token in name for token in ("timeout", "connecterror", "readerror", "protocolerror")
    )


def _build_candidate_models(primary: str, fallback_csv: str) -> list[str]:
    ordered: list[str] = []
    for raw in [primary, *fallback_csv.split(",")]:
        name = raw.strip().removeprefix("models/")
        if name and name not in ordered:
            ordered.append(name)
    return ordered


class GeminiExtractor(BaseLogger):
    def __init__(
        self,
        settings: Settings,
        system_instruction: str,
        client: Any | None = None,
    ) -> None:
        if not client and not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY must be configured for GeminiExtractor.")
        self._candidates = _build_candidate_models(
            settings.gemini_model,
            settings.gemini_fallback_models,
        )
        self._model = self._candidates[0]
        self._temperature = settings.gemini_temperature
        self._system_instruction = system_instruction
        self._client = client or genai.Client(
            api_key=settings.gemini_api_key,
            http_options=types.HttpOptions(timeout=60000),
        )

    @property
    def model_name(self) -> str:
        return self._model

    def probe_available_model(self, sample_crop: QuestionCrop | None = None) -> str:
        for candidate in self._candidates:
            try:
                if sample_crop is not None:
                    self._call_model(candidate, sample_crop)
                else:
                    self._client.models.generate_content(
                        model=candidate,
                        contents="Reply OK",
                        config=types.GenerateContentConfig(temperature=0.0),
                    )
                self._model = candidate
                self.log.info("gemini_model_selected", model=candidate)
                return candidate
            except (ValidationError, RuntimeError) as exc:
                self.log.warning(
                    "gemini_probe_failed",
                    model=candidate,
                    error=str(exc),
                )
                continue
            except genai_errors.APIError as exc:
                self.log.warning(
                    "gemini_probe_failed",
                    model=candidate,
                    code=exc.code,
                    status=exc.status,
                )
            except Exception as exc:
                if _is_transient_network_error(exc):
                    self.log.warning(
                        "gemini_probe_timeout",
                        model=candidate,
                        error=str(exc),
                    )
                    continue
                raise
        raise RuntimeError(f"No Gemini model available from candidates: {self._candidates}")

    def _call_model(
        self, model: str, crop: QuestionCrop
    ) -> tuple[ExtractedQuestion, dict[str, Any]]:
        user_prompt = (
            f"Transcribe question Q.{crop.question_number} from this image into the required JSON schema. "
            "Follow all LaTeX and fidelity rules from the system instruction. "
            "For any diagram, plot, circuit, tree, or option image, provide normalized bounding box "
            "coordinates [ymin, xmin, ymax, xmax] in the 0-1000 range relative to this cropped image."
        )
        if crop.text_layer:
            user_prompt += f"\n\nPDF text layer (reference only; trust the image for math/layout):\n{crop.text_layer}"

        response = self._client.models.generate_content(
            model=model,
            contents=[
                types.Part.from_bytes(data=crop.png_bytes, mime_type="image/png"),
                user_prompt,
            ],
            config=types.GenerateContentConfig(
                system_instruction=self._system_instruction,
                temperature=self._temperature,
                response_mime_type="application/json",
                response_schema=ExtractedQuestion,
            ),
        )
        raw_text = (response.text or "").strip()
        if not raw_text:
            finish_reason = None
            if response.candidates:
                finish_reason = response.candidates[0].finish_reason
            raise RuntimeError(f"Empty response from {model} (finish_reason={finish_reason}).")
        parsed = ExtractedQuestion.model_validate_json(raw_text)
        return parsed, parsed.model_dump(mode="json")

    @retry(
        reraise=True,
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=2.0, min=4, max=30),
        retry=retry_if_exception_type(
            (TimeoutError, ConnectionError, RuntimeError, genai_errors.ServerError)
        ),
    )
    def extract(self, crop: QuestionCrop) -> tuple[ExtractedQuestion, dict[str, Any]]:
        ordered = [self._model, *(m for m in self._candidates if m != self._model)]
        last_exc: Exception | None = None
        for candidate in ordered:
            try:
                parsed, raw_dict = self._call_model(candidate, crop)
                if candidate != self._model:
                    self.log.info(
                        "gemini_model_switched",
                        previous=self._model,
                        current=candidate,
                    )
                    self._model = candidate
                self.log.info(
                    "question_extracted",
                    question_number=crop.question_number,
                    model=self._model,
                    q_type=parsed.type,
                    figures=len(parsed.figures),
                )
                return parsed, raw_dict
            except (ValidationError, RuntimeError) as exc:
                last_exc = exc
                self.log.warning(
                    "gemini_bad_response_fallback",
                    model=candidate,
                    question_number=crop.question_number,
                    error=str(exc),
                )
                continue
            except genai_errors.APIError as exc:
                last_exc = exc
                if exc.code in {429, 503, 500, 404}:
                    self.log.warning(
                        "gemini_model_fallback",
                        model=candidate,
                        code=exc.code,
                        status=exc.status,
                    )
                    continue
                raise
            except Exception as exc:
                if _is_transient_network_error(exc):
                    last_exc = exc
                    self.log.warning(
                        "gemini_timeout_fallback",
                        model=candidate,
                        question_number=crop.question_number,
                        error=str(exc),
                    )
                    continue
                raise
        if last_exc is not None:
            raise last_exc
        raise RuntimeError("No Gemini model candidates configured.")

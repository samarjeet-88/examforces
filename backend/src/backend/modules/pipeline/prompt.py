from pathlib import Path

PROMPT_VERSION = "1.1.0"
DEFAULT_PROMPT_PATH = Path(__file__).resolve().parents[4] / "QUESTION_EXTRACTION_PROMPT.md"


class PromptLoader:
    def __init__(self, prompt_path: Path | None = None) -> None:
        self._prompt_path = prompt_path or DEFAULT_PROMPT_PATH

    def load_system_instruction(self) -> str:
        if not self._prompt_path.exists():
            raise FileNotFoundError(f"Extraction prompt not found at {self._prompt_path}")
        return self._prompt_path.read_text(encoding="utf-8").strip()

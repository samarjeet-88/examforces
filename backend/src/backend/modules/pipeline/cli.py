import argparse
import asyncio
from pathlib import Path

from backend.modules.core.config import get_settings
from backend.modules.core.database import Database
from backend.modules.core.logging import setup_logging
from backend.modules.pipeline.embedder import GeminiEmbedder
from backend.modules.pipeline.extractor import GeminiExtractor
from backend.modules.pipeline.key_parser import AnswerKeyParser
from backend.modules.pipeline.prompt import PromptLoader
from backend.modules.pipeline.repository import PipelineRepository
from backend.modules.pipeline.service import (
    IngestionService,
    discover_cs_papers,
    discover_da_papers,
)
from backend.modules.pipeline.splitter import GatePdfSplitter
from backend.modules.pipeline.validator import QuestionValidator
from backend.modules.storage import create_storage


def _parse_years(raw: str | None) -> set[int] | None:
    if not raw:
        return None
    return {int(item.strip()) for item in raw.split(",") if item.strip()}


async def _run(
    papers_dir: Path,
    paper: str,
    year: int | None,
    years: set[int] | None,
    exclude_years: set[int] | None,
    set_no: int | None,
    force: bool,
) -> None:
    settings = get_settings()
    setup_logging(settings)

    specs = discover_cs_papers(papers_dir) if paper == "CS" else discover_da_papers(papers_dir)
    if year is not None:
        specs = [spec for spec in specs if spec.year == year]
    if years is not None:
        specs = [spec for spec in specs if spec.year in years]
    if exclude_years is not None:
        specs = [spec for spec in specs if spec.year not in exclude_years]
    if set_no is not None:
        specs = [spec for spec in specs if spec.set_no == set_no]
    if not specs:
        raise SystemExit(f"No matching GATE {paper} papers found in {papers_dir}")

    db = Database(settings)
    await db.open()
    try:
        storage = create_storage(settings)
        repo = PipelineRepository(db)
        system_instruction = PromptLoader().load_system_instruction()
        topic_exam = f"{specs[0].exam}_{specs[0].paper}"
        leaf_topics = await repo.get_leaf_topics(topic_exam)
        if leaf_topics:
            topic_lines = "\n".join(f"- {item['slug']}: {item['name']}" for item in leaf_topics)
            system_instruction = (
                f"{system_instruction}\n\n## ALLOWED TOPIC SLUGS ({topic_exam})\n"
                "Pick 1 to 3 exact slugs from this list only. Never invent new slugs.\n"
                f"{topic_lines}"
            )
        service = IngestionService(
            settings=settings,
            db=db,
            repo=repo,
            storage=storage,
            splitter=GatePdfSplitter(render_dpi=settings.pipeline_render_dpi),
            extractor=GeminiExtractor(settings=settings, system_instruction=system_instruction),
            validator=QuestionValidator(),
            key_parser=AnswerKeyParser(),
            embedder=GeminiEmbedder(settings=settings),
        )
        for spec in specs:
            await service.ingest_paper(spec, force=force)
    finally:
        await db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest GATE previous year papers")
    parser.add_argument(
        "--papers-dir",
        type=Path,
        default=Path("DAPREVIOUSYEAR"),
    )
    parser.add_argument("--paper", choices=("DA", "CS"), default="DA")
    parser.add_argument("--year", type=int, default=None)
    parser.add_argument("--years", type=str, default=None)
    parser.add_argument("--exclude-years", type=str, default=None)
    parser.add_argument("--set", dest="set_no", type=int, default=None)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    asyncio.run(
        _run(
            args.papers_dir,
            args.paper,
            args.year,
            _parse_years(args.years),
            _parse_years(args.exclude_years),
            args.set_no,
            args.force,
        )
    )


if __name__ == "__main__":
    main()

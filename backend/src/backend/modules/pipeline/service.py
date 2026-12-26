import asyncio
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from backend.modules.core.config import Settings
from backend.modules.core.database import Database
from backend.modules.core.logging import BaseLogger
from backend.modules.pipeline.embedder import GeminiEmbedder
from backend.modules.pipeline.extractor import GeminiExtractor
from backend.modules.pipeline.key_parser import AnswerKeyParser
from backend.modules.pipeline.repository import PipelineRepository
from backend.modules.pipeline.schemas import ExtractedQuestion
from backend.modules.pipeline.splitter import GatePdfSplitter
from backend.modules.pipeline.validator import QuestionValidator
from backend.modules.storage import BaseStorage, StorageKeyBuilder

_ASSET_LINK_RE = re.compile(r"(!\[[^\]]*\]\()figure:(\d+)(\))")


@dataclass(frozen=True)
class PaperSpec:
    exam: str
    paper: str
    year: int
    pdf_path: Path
    answer_key_path: Path
    set_no: int | None = None


def discover_da_papers(papers_dir: Path) -> list[PaperSpec]:
    specs: list[PaperSpec] = []
    for pdf_path in sorted(papers_dir.glob("DA*.pdf")):
        if "keys" in pdf_path.name.lower():
            continue
        match = re.match(r"DA(\d{4})\.pdf$", pdf_path.name)
        if not match:
            continue
        year = int(match.group(1))
        key_path = papers_dir / f"DA_Keys_{year}.pdf"
        if not key_path.exists():
            raise FileNotFoundError(f"Missing answer key for {pdf_path.name}: expected {key_path}")
        specs.append(
            PaperSpec(
                exam="GATE",
                paper="DA",
                year=year,
                pdf_path=pdf_path,
                answer_key_path=key_path,
            )
        )
    return specs


def discover_cs_papers(papers_dir: Path) -> list[PaperSpec]:
    specs: list[PaperSpec] = []
    for pdf_path in sorted(papers_dir.glob("GATE-CS-*-Master-Question-Paper.pdf")):
        match = re.match(
            r"GATE-CS-(\d{4})-Set-(\d+)-Master-Question-Paper\.pdf$",
            pdf_path.name,
        )
        if not match:
            continue
        year = int(match.group(1))
        set_no = int(match.group(2))
        key_path = papers_dir / f"GATE-CS-{year}-Set-{set_no}-Answer-Key.pdf"
        if not key_path.exists():
            continue
        specs.append(
            PaperSpec(
                exam="GATE",
                paper="CS",
                year=year,
                set_no=set_no,
                pdf_path=pdf_path,
                answer_key_path=key_path,
            )
        )
    return specs


def replace_figure_placeholders(text: str, asset_id_map: dict[int, UUID]) -> str:
    def _sub(match: re.Match[str]) -> str:
        fig_id = int(match.group(2))
        if fig_id not in asset_id_map:
            return match.group(0)
        return f"{match.group(1)}asset:{asset_id_map[fig_id]}{match.group(3)}"

    return _ASSET_LINK_RE.sub(_sub, text)


class IngestionService(BaseLogger):
    def __init__(
        self,
        *,
        settings: Settings,
        db: Database,
        repo: PipelineRepository,
        storage: BaseStorage,
        splitter: GatePdfSplitter,
        extractor: GeminiExtractor,
        validator: QuestionValidator,
        key_parser: AnswerKeyParser,
        embedder: GeminiEmbedder | None = None,
    ) -> None:
        self._settings = settings
        self._db = db
        self._repo = repo
        self._storage = storage
        self._splitter = splitter
        self._extractor = extractor
        self._validator = validator
        self._key_parser = key_parser
        self._embedder = embedder

    async def ingest_paper(self, spec: PaperSpec, *, force: bool = False) -> dict[str, int]:
        pdf_key = StorageKeyBuilder.paper_pdf(spec.exam, spec.paper, spec.year, spec.set_no)
        key_key = StorageKeyBuilder.answer_key_pdf(spec.exam, spec.paper, spec.year, spec.set_no)

        if force or not self._storage.exists(pdf_key):
            self._storage.upload(
                pdf_key, spec.pdf_path.read_bytes(), content_type="application/pdf"
            )
        if force or not self._storage.exists(key_key):
            self._storage.upload(
                key_key,
                spec.answer_key_path.read_bytes(),
                content_type="application/pdf",
            )

        async with self._db.transaction() as conn:
            source_id = await self._repo.upsert_source(
                name=f"{spec.exam} Official",
                conn=conn,
            )
            paper_id = await self._repo.upsert_exam_paper(
                source_id=source_id,
                exam=spec.exam,
                paper=spec.paper,
                year=spec.year,
                set_no=spec.set_no,
                pdf_storage_key=pdf_key,
                answer_key_storage_key=key_key,
                storage_provider=self._storage.provider_name,
                conn=conn,
            )

        answer_keys_by_section = self._key_parser.parse_pdf_by_section(spec.answer_key_path)
        answer_keys = {q_num: entry for (_sec, q_num), entry in answer_keys_by_section.items()}
        crops = self._splitter.split_pdf(spec.pdf_path)
        has_section_restart = any(c.section == "CS" and c.question_number == 1 for c in crops)
        if crops:
            self._extractor.probe_available_model(crops[0])

        stats = {"ingested": 0, "skipped": 0, "invalid": 0}
        for crop in crops:
            stored_q_num = (
                crop.question_number + 10
                if has_section_restart and crop.section == "CS"
                else crop.question_number
            )
            if not force and await self._repo.has_question_for_paper(paper_id, stored_q_num):
                stats["skipped"] += 1
                continue

            try:
                extracted, raw_json = self._extractor.extract(crop)
            except Exception as exc:
                self.log.warning(
                    "question_extraction_failed_skipped",
                    paper=f"{spec.exam}-{spec.paper}-{spec.year}",
                    question_number=stored_q_num,
                    error=str(exc),
                )
                stats["invalid"] += 1
                continue
            if extracted.question_number != stored_q_num:
                extracted = extracted.model_copy(update={"question_number": stored_q_num})
            if crop.section and not extracted.section:
                extracted = extracted.model_copy(update={"section": crop.section})
            validation = self._validator.validate(extracted)

            await self._repo.save_candidate(
                paper_id=paper_id,
                question_number=stored_q_num,
                source_crop_key=None,
                model_name=self._extractor.model_name,
                prompt_version=self._settings.pipeline_prompt_version,
                raw_json=raw_json,
                validation_status="valid" if validation.is_valid else "invalid",
                validation_errors=validation.errors,
                transcription_notes=extracted.transcription_notes,
            )

            if not validation.is_valid:
                self.log.warning(
                    "question_validation_failed",
                    paper=f"{spec.exam}-{spec.paper}-{spec.year}",
                    question_number=stored_q_num,
                    errors=validation.errors,
                )
                stats["invalid"] += 1
            else:
                await self._persist_valid_question(
                    source_id=source_id,
                    paper_id=paper_id,
                    spec=spec,
                    crop_obj=crop,
                    extracted=extracted,
                    validation=validation,
                    key_entry=(
                        answer_keys_by_section.get((crop.section, crop.question_number))
                        or answer_keys.get(crop.question_number)
                    ),
                )
                stats["ingested"] += 1

            if self._settings.gemini_request_delay_sec > 0:
                await asyncio.sleep(self._settings.gemini_request_delay_sec)

        self.log.info(
            "paper_ingestion_complete",
            paper=f"{spec.exam}-{spec.paper}-{spec.year}",
            **stats,
        )
        return stats

    async def _persist_valid_question(
        self,
        *,
        source_id: UUID,
        paper_id: UUID,
        spec: PaperSpec,
        crop_obj,
        extracted: ExtractedQuestion,
        validation,
        key_entry,
    ) -> None:
        uploaded_figures: list[tuple[int, str, str, int, int, str, str]] = []
        for fig in extracted.figures:
            fig_bytes, fig_w, fig_h = self._splitter.crop_figure(spec.pdf_path, crop_obj, fig.bbox)
            fig_key = StorageKeyBuilder.question_figure(
                spec.exam,
                spec.paper,
                spec.year,
                extracted.question_number,
                fig.figure_id,
                spec.set_no,
            )
            self._storage.upload(fig_key, fig_bytes, content_type="image/png")
            kind = "option_image" if fig.target == "option" else "figure"
            uploaded_figures.append(
                (
                    fig.figure_id,
                    kind,
                    fig_key,
                    fig_w,
                    fig_h,
                    fig.alt_text,
                    hashlib.sha256(fig_bytes).hexdigest(),
                )
            )

        correct_labels = set(key_entry.correct_labels) if key_entry else set()
        embedding: list[float] | None = (
            self._embedder.embed(extracted) if self._embedder is not None else None
        )

        async with self._db.transaction() as conn:
            question_id = await self._repo.insert_question(
                source_id=source_id,
                paper_id=paper_id,
                question=extracted,
                validation=validation,
                key_entry=key_entry,
                statement_md=extracted.statement_md,
                conn=conn,
            )

            asset_id_map: dict[int, UUID] = {}
            for fig_id, kind, fig_key, fig_w, fig_h, alt_text, fig_sha in uploaded_figures:
                asset_id = await self._repo.upsert_asset(
                    question_id=question_id,
                    kind=kind,
                    storage_provider=self._storage.provider_name,
                    storage_key=fig_key,
                    alt_text=alt_text,
                    width=fig_w,
                    height=fig_h,
                    position=fig_id,
                    sha256=fig_sha,
                    conn=conn,
                )
                asset_id_map[fig_id] = asset_id

            final_statement = replace_figure_placeholders(extracted.statement_md, asset_id_map)
            if final_statement != extracted.statement_md:
                await self._repo.update_statement_md(
                    question_id=question_id,
                    statement_md=final_statement,
                    conn=conn,
                )

            options = [
                (
                    opt.label,
                    replace_figure_placeholders(opt.text_md, asset_id_map),
                    opt.label in correct_labels,
                )
                for opt in extracted.options
            ]
            await self._repo.upsert_options(
                question_id=question_id,
                options=options,
                conn=conn,
            )
            if extracted.topics:
                await self._repo.attach_topics_by_slug(
                    question_id=question_id,
                    exam=f"{spec.exam}_{spec.paper}",
                    topic_slugs=extracted.topics,
                    conn=conn,
                )
            if embedding is not None and self._embedder is not None:
                await self._repo.upsert_embedding(
                    question_id=question_id,
                    model=self._embedder.model_name,
                    embedding=embedding,
                    conn=conn,
                )

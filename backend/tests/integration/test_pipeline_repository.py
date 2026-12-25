import asyncio
from decimal import Decimal
from uuid import UUID

import pytest

from backend.modules.core.config import Settings
from backend.modules.core.database import Database
from backend.modules.pipeline.repository import PipelineRepository
from backend.modules.pipeline.schemas import ExtractedOption, ExtractedQuestion
from backend.modules.pipeline.validator import QuestionValidator


@pytest.mark.integration
def test_pipeline_repository_idempotent_insert(integration_settings: Settings) -> None:
    async def _run() -> None:
        db = Database(integration_settings)
        await db.open()
        repo = PipelineRepository(db)
        validator = QuestionValidator()
        try:
            async with db.transaction() as conn:
                source_id = await repo.upsert_source("GATE Test Source", conn=conn)
                paper_id = await repo.upsert_exam_paper(
                    source_id=source_id,
                    exam="GATE",
                    paper="DA",
                    year=2099,
                    pdf_storage_key="gate/da/2099/paper.pdf",
                    storage_provider="s3",
                    conn=conn,
                )
                question = ExtractedQuestion(
                    question_number=1,
                    section="DA",
                    type="MCQ",
                    marks=Decimal("1"),
                    negative_marks=Decimal("0.33"),
                    statement_md=r"What is $2 + 2$?",
                    options=[
                        ExtractedOption(label="A", text_md="$3$"),
                        ExtractedOption(label="B", text_md="$4$"),
                        ExtractedOption(label="C", text_md="$5$"),
                        ExtractedOption(label="D", text_md="$6$"),
                    ],
                    topics=["prob-basics", "la-eigen", "nonexistent-slug"],
                    difficulty="easy",
                    solution_md=r"Adding $2$ and $2$ gives $4$.",
                )
                validation = validator.validate(question)
                assert validation.is_valid

                candidate_id = await repo.save_candidate(
                    paper_id=paper_id,
                    question_number=1,
                    source_crop_key="gate/da/2099/crops/q01.png",
                    model_name="gemini-2.5-flash",
                    prompt_version="v1",
                    raw_json=question.model_dump(mode="json"),
                    validation_status="valid",
                    validation_errors=[],
                    transcription_notes=[],
                    conn=conn,
                )
                assert isinstance(candidate_id, UUID)
                assert candidate_id.version == 7

                question_id = await repo.insert_question(
                    source_id=source_id,
                    paper_id=paper_id,
                    question=question,
                    validation=validation,
                    key_entry=None,
                    statement_md=question.statement_md,
                    conn=conn,
                )
                await repo.upsert_options(
                    question_id=question_id,
                    options=[
                        (opt.label, opt.text_md, opt.label == "B") for opt in question.options
                    ],
                    conn=conn,
                )
                asset_id = await repo.upsert_asset(
                    question_id=question_id,
                    kind="source_crop",
                    storage_provider="s3",
                    storage_key="gate/da/2099/crops/q01.png",
                    alt_text="Q1",
                    width=100,
                    height=100,
                    position=0,
                    sha256="abc",
                    conn=conn,
                )
                assert isinstance(asset_id, UUID)
                assert asset_id.version == 7
                assert isinstance(question_id, UUID)
                assert question_id.version == 7
                leaf_topics = await repo.get_leaf_topics("GATE_DA", conn=conn)
                assert len(leaf_topics) > 50
                topic_ids = await repo.attach_topics_by_slug(
                    question_id=question_id,
                    exam="GATE_DA",
                    topic_slugs=question.topics,
                    conn=conn,
                )
                assert len(topic_ids) == 2
                assert all(isinstance(tid, UUID) and tid.version == 7 for tid in topic_ids)
                await repo.upsert_embedding(
                    question_id=question_id,
                    model="gemini-embedding-2",
                    embedding=[0.01] * 768,
                    conn=conn,
                )
                assert await repo.has_question_for_paper(paper_id, 1, conn=conn) is True
                raise RuntimeError("rollback test data")
        except RuntimeError as exc:
            assert str(exc) == "rollback test data"
        finally:
            await db.close()

    asyncio.run(_run())

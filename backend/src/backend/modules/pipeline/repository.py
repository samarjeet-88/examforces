import json
from typing import Any
from uuid import UUID

from psycopg import AsyncConnection

from backend.modules.core.database import BaseRepository
from backend.modules.pipeline.schemas import (
    AnswerKeyEntry,
    ExtractedQuestion,
    ValidationResult,
)


class PipelineRepository(BaseRepository):
    async def upsert_source(
        self,
        name: str,
        url: str | None = None,
        license_name: str | None = None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> UUID:
        return await self.run(
            """
            INSERT INTO sources (name, url, license)
            VALUES (%s, %s, %s)
            ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
            RETURNING id
            """,
            (name, url, license_name),
            fetch="value",
            conn=conn,
            query_name="upsert_source",
        )

    async def upsert_exam_paper(
        self,
        *,
        source_id: UUID,
        exam: str,
        paper: str,
        year: int,
        set_no: int | None = None,
        pdf_storage_key: str | None = None,
        answer_key_storage_key: str | None = None,
        storage_provider: str | None = None,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> UUID:
        return await self.run(
            """
            INSERT INTO exam_papers (
                source_id, exam, paper, year, set_no,
                pdf_storage_key, answer_key_storage_key, storage_provider
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (exam, paper, year, set_no) DO UPDATE SET
                pdf_storage_key = COALESCE(EXCLUDED.pdf_storage_key, exam_papers.pdf_storage_key),
                answer_key_storage_key = COALESCE(
                    EXCLUDED.answer_key_storage_key,
                    exam_papers.answer_key_storage_key
                ),
                storage_provider = COALESCE(EXCLUDED.storage_provider, exam_papers.storage_provider)
            RETURNING id
            """,
            (
                source_id,
                exam,
                paper,
                year,
                set_no,
                pdf_storage_key,
                answer_key_storage_key,
                storage_provider,
            ),
            fetch="value",
            conn=conn,
            query_name="upsert_exam_paper",
        )

    async def has_question_for_paper(
        self,
        paper_id: UUID,
        question_number: int,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> bool:
        value = await self.run(
            "SELECT 1 FROM question_appearances WHERE paper_id = %s AND question_number = %s",
            (paper_id, question_number),
            fetch="value",
            conn=conn,
            query_name="has_question_for_paper",
        )
        return value is not None

    async def save_candidate(
        self,
        *,
        paper_id: UUID,
        question_number: int,
        source_crop_key: str | None,
        model_name: str,
        prompt_version: str,
        raw_json: dict[str, Any],
        validation_status: str,
        validation_errors: list[str],
        transcription_notes: list[str],
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> UUID:
        return await self.run(
            """
            INSERT INTO extraction_candidates (
                paper_id, question_number, source_crop_key, model_name,
                prompt_version, raw_json, validation_status,
                validation_errors, transcription_notes
            )
            VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, %s::jsonb, %s::jsonb)
            ON CONFLICT (paper_id, question_number, model_name, prompt_version)
            DO UPDATE SET
                source_crop_key = EXCLUDED.source_crop_key,
                raw_json = EXCLUDED.raw_json,
                validation_status = EXCLUDED.validation_status,
                validation_errors = EXCLUDED.validation_errors,
                transcription_notes = EXCLUDED.transcription_notes
            RETURNING id
            """,
            (
                paper_id,
                question_number,
                source_crop_key,
                model_name,
                prompt_version,
                json.dumps(raw_json),
                validation_status,
                json.dumps(validation_errors),
                json.dumps(transcription_notes),
            ),
            fetch="value",
            conn=conn,
            query_name="save_candidate",
        )

    async def insert_question(
        self,
        *,
        source_id: UUID,
        paper_id: UUID,
        question: ExtractedQuestion,
        validation: ValidationResult,
        key_entry: AnswerKeyEntry | None,
        statement_md: str,
        conn: AsyncConnection[dict[str, Any]],
    ) -> UUID:
        q_type = key_entry.question_type if key_entry else question.type
        marks = key_entry.marks if key_entry and key_entry.marks is not None else question.marks
        negative_marks = 0 if q_type != "MCQ" else question.negative_marks
        section = key_entry.section if key_entry and key_entry.section else question.section
        key_status = key_entry.key_status if key_entry else "normal"
        nat_min = key_entry.nat_min if key_entry else None
        nat_max = key_entry.nat_max if key_entry else None

        existing_id = await self.run(
            "SELECT id FROM questions WHERE text_hash = %s",
            (validation.text_hash,),
            fetch="value",
            conn=conn,
            query_name="find_question_by_hash",
        )
        difficulty_source = "llm" if question.difficulty is not None else None

        if existing_id is not None:
            question_id: UUID = existing_id
        else:
            question_id = await self.run(
                """
                INSERT INTO questions (
                    source_id, paper_id, question_number, section, type,
                    marks, negative_marks, statement_md, nat_min, nat_max,
                    solution_md, difficulty, difficulty_source,
                    review_status, key_status, text_hash, content_hash
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending', %s, %s, %s)
                RETURNING id
                """,
                (
                    source_id,
                    paper_id,
                    question.question_number,
                    section,
                    q_type,
                    marks,
                    negative_marks,
                    statement_md,
                    nat_min,
                    nat_max,
                    question.solution_md,
                    question.difficulty,
                    difficulty_source,
                    key_status,
                    validation.text_hash,
                    validation.content_hash,
                ),
                fetch="value",
                conn=conn,
                query_name="insert_question",
            )

        await self.run(
            """
            INSERT INTO question_appearances (
                question_id, paper_id, question_number, section,
                marks, negative_marks, key_status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (paper_id, question_number) DO UPDATE SET
                question_id = EXCLUDED.question_id,
                section = EXCLUDED.section,
                marks = EXCLUDED.marks,
                negative_marks = EXCLUDED.negative_marks,
                key_status = EXCLUDED.key_status
            """,
            (
                question_id,
                paper_id,
                question.question_number,
                section,
                marks,
                negative_marks,
                key_status,
            ),
            conn=conn,
            query_name="upsert_question_appearance",
        )
        return question_id

    async def upsert_options(
        self,
        *,
        question_id: UUID,
        options: list[tuple[str, str, bool]],
        conn: AsyncConnection[dict[str, Any]],
    ) -> None:
        if not options:
            return
        await self.run(
            """
            INSERT INTO options (question_id, label, text_md, is_correct)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (question_id, label) DO UPDATE SET
                text_md = EXCLUDED.text_md,
                is_correct = EXCLUDED.is_correct
            """,
            [(question_id, label, text_md, is_correct) for label, text_md, is_correct in options],
            many=True,
            conn=conn,
            query_name="upsert_options",
        )

    async def upsert_asset(
        self,
        *,
        question_id: UUID,
        kind: str,
        storage_provider: str,
        storage_key: str,
        alt_text: str | None,
        width: int,
        height: int,
        position: int,
        sha256: str,
        conn: AsyncConnection[dict[str, Any]],
    ) -> UUID:
        return await self.run(
            """
            INSERT INTO question_assets (
                question_id, kind, storage_provider, storage_key,
                mime_type, alt_text, width, height, position, sha256
            )
            VALUES (%s, %s, %s, %s, 'image/png', %s, %s, %s, %s, %s)
            ON CONFLICT (question_id, kind, position) DO UPDATE SET
                storage_provider = EXCLUDED.storage_provider,
                storage_key = EXCLUDED.storage_key,
                alt_text = EXCLUDED.alt_text,
                width = EXCLUDED.width,
                height = EXCLUDED.height,
                sha256 = EXCLUDED.sha256
            RETURNING id
            """,
            (
                question_id,
                kind,
                storage_provider,
                storage_key,
                alt_text,
                width,
                height,
                position,
                sha256,
            ),
            fetch="value",
            conn=conn,
            query_name="upsert_asset",
        )

    async def update_statement_md(
        self,
        *,
        question_id: UUID,
        statement_md: str,
        conn: AsyncConnection[dict[str, Any]],
    ) -> None:
        await self.run(
            "UPDATE questions SET statement_md = %s, updated_at = now() WHERE id = %s",
            (statement_md, question_id),
            conn=conn,
            query_name="update_statement_md",
        )

    async def get_leaf_topics(
        self,
        exam: str,
        conn: AsyncConnection[dict[str, Any]] | None = None,
    ) -> list[dict[str, str]]:
        return await self.run(
            """
            SELECT t.slug, t.name
            FROM topics t
            WHERE t.exam = %s
              AND NOT EXISTS (
                  SELECT 1 FROM topics c WHERE c.parent_id = t.id
              )
            ORDER BY t.slug
            """,
            (exam,),
            fetch="all",
            conn=conn,
            query_name="get_leaf_topics",
        )

    async def attach_topics_by_slug(
        self,
        *,
        question_id: UUID,
        exam: str,
        topic_slugs: list[str],
        conn: AsyncConnection[dict[str, Any]],
    ) -> list[UUID]:
        normalized = [slug.strip().lower() for slug in topic_slugs if slug and slug.strip()]
        if not normalized:
            return []
        rows = await self.run(
            """
            SELECT id, slug
            FROM topics
            WHERE exam = %s AND slug = ANY(%s)
            """,
            (exam, normalized),
            fetch="all",
            conn=conn,
            query_name="find_topics_by_slug",
        )
        found_slugs = {row["slug"] for row in rows}
        unknown = sorted(set(normalized) - found_slugs)
        if unknown:
            self.log.warning(
                "unknown_topic_slugs_skipped",
                exam=exam,
                question_id=str(question_id),
                slugs=unknown,
            )
        topic_ids: list[UUID] = [row["id"] for row in rows]
        if topic_ids:
            await self.run(
                """
                INSERT INTO question_topics (question_id, topic_id)
                VALUES (%s, %s)
                ON CONFLICT (question_id, topic_id) DO NOTHING
                """,
                [(question_id, topic_id) for topic_id in topic_ids],
                many=True,
                conn=conn,
                query_name="attach_question_topics",
            )
        return topic_ids

    async def upsert_embedding(
        self,
        *,
        question_id: UUID,
        model: str,
        embedding: list[float],
        conn: AsyncConnection[dict[str, Any]],
    ) -> None:
        await self.run(
            """
            INSERT INTO question_embeddings (question_id, model, embedding)
            VALUES (%s, %s, %s::vector)
            ON CONFLICT (question_id) DO UPDATE SET
                model = EXCLUDED.model,
                embedding = EXCLUDED.embedding
            """,
            (question_id, model, embedding),
            conn=conn,
            query_name="upsert_embedding",
        )

import asyncio
from typing import Literal

from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, Field

from backend.modules.core.config import get_settings
from backend.modules.core.database import Database
from backend.modules.core.logging import setup_logging
from backend.modules.pipeline.repository import PipelineRepository
from backend.modules.pipeline.validator import QuestionValidator


class BackfillEnrichment(BaseModel):
    topics: list[str] = Field(min_length=1, max_length=3)
    difficulty: Literal["easy", "medium", "hard"]
    solution_md: str = Field(min_length=1)


def _candidate_models(primary: str, fallback_csv: str) -> list[str]:
    ordered: list[str] = []
    for raw in [primary, *fallback_csv.split(",")]:
        name = raw.strip().removeprefix("models/")
        if name and name not in ordered:
            ordered.append(name)
    return ordered


def _generate_enrichment(
    client: genai.Client,
    models: list[str],
    system_instruction: str,
    prompt: str,
) -> BackfillEnrichment:
    last_exc: Exception | None = None
    for model in models:
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.0,
                    response_mime_type="application/json",
                    response_schema=BackfillEnrichment,
                ),
            )
            raw_text = (response.text or "").strip()
            if not raw_text:
                raise RuntimeError(f"Empty response from {model}")
            return BackfillEnrichment.model_validate_json(raw_text)
        except (genai_errors.APIError, RuntimeError) as exc:
            last_exc = exc
            print(f"  model {model} failed ({exc}), trying next...")
            continue
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("No Gemini models available.")


async def _run() -> None:
    settings = get_settings()
    setup_logging(settings)
    client = genai.Client(api_key=settings.gemini_api_key)
    models = _candidate_models(settings.gemini_model, settings.gemini_fallback_models)
    validator = QuestionValidator()

    db = Database(settings)
    await db.open()
    repo = PipelineRepository(db)
    try:
        rows = await repo.run(
            """
            SELECT
                q.id,
                q.question_number,
                q.type,
                q.statement_md,
                q.difficulty,
                q.solution_md,
                p.exam,
                p.paper,
                p.year,
                (
                    SELECT COUNT(*) FROM question_topics qt WHERE qt.question_id = q.id
                ) AS topic_count
            FROM questions q
            JOIN exam_papers p ON p.id = q.paper_id
            WHERE q.difficulty IS NULL
               OR q.solution_md IS NULL
               OR trim(q.solution_md) = ''
               OR NOT EXISTS (
                   SELECT 1 FROM question_topics qt WHERE qt.question_id = q.id
               )
            ORDER BY p.year, q.question_number
            """,
            fetch="all",
        )
        print(f"Found {len(rows)} question(s) to backfill.")
        for row in rows:
            topic_exam = f"{row['exam']}_{row['paper']}"
            leaf_topics = await repo.get_leaf_topics(topic_exam)
            slug_lines = "\n".join(f"- {t['slug']}: {t['name']}" for t in leaf_topics)
            system_instruction = (
                "You enrich existing exam questions with syllabus topic slugs, difficulty, "
                "and a concise step-by-step solution in Markdown + KaTeX LaTeX ($...$ / $$...$$). "
                "Never use Unicode math symbols. Pick 1 to 3 exact slugs from the list below.\n\n"
                f"{slug_lines}"
            )
            options = await repo.run(
                "SELECT label, text_md, is_correct FROM options WHERE question_id = %s ORDER BY label",
                (row["id"],),
                fetch="all",
            )
            opt_text = "\n".join(
                f"{o['label']}) {o['text_md']}" + (" [CORRECT]" if o["is_correct"] else "")
                for o in options
            )
            prompt = f"Question ({row['type']}):\n{row['statement_md']}\n\nOptions:\n{opt_text}"
            enrichment = _generate_enrichment(client, models, system_instruction, prompt)
            sol_errors = validator._check_text(enrichment.solution_md)
            if sol_errors:
                print(
                    f"  Q.{row['question_number']} solution warnings: {sol_errors} (saving anyway)"
                )

            async with db.transaction() as conn:
                await repo.run(
                    """
                    UPDATE questions
                    SET
                        difficulty = COALESCE(difficulty, %s),
                        difficulty_source = COALESCE(difficulty_source, 'llm'),
                        solution_md = COALESCE(NULLIF(trim(solution_md), ''), %s),
                        updated_at = now()
                    WHERE id = %s
                    """,
                    (enrichment.difficulty, enrichment.solution_md, row["id"]),
                    conn=conn,
                )
                if row["topic_count"] == 0:
                    await repo.attach_topics_by_slug(
                        question_id=row["id"],
                        exam=topic_exam,
                        topic_slugs=enrichment.topics,
                        conn=conn,
                    )
            print(
                f"  Backfilled {row['exam']} {row['paper']} {row['year']} Q.{row['question_number']}: "
                f"difficulty={enrichment.difficulty}, topics={enrichment.topics}"
            )
    finally:
        await db.close()


def main() -> None:
    asyncio.run(_run())


if __name__ == "__main__":
    main()

from typing import Any
from uuid import UUID

from backend.modules.auth.schemas import UserOut
from backend.modules.core.database import Database
from backend.modules.core.exceptions import NotFoundError, ValidationFailedError
from backend.modules.core.logging import BaseLogger
from backend.modules.core.response import PaginatedResponse
from backend.modules.questions.repository import QuestionRepository
from backend.modules.questions.schemas import (
    AttemptResultOut,
    AttemptSubmitRequest,
    QuestionAssetOut,
    QuestionDetailOut,
    QuestionListFilters,
    QuestionListItem,
    QuestionOptionOut,
    QuestionTopicOut,
)
from backend.modules.search import SearchSearcher, escape_filter_value
from backend.modules.storage import BaseStorage
from backend.modules.utils.pagination import PaginationParams, paginate_response


def build_filter_expression(
    filters: QuestionListFilters,
    *,
    effective_exams: tuple[str, ...],
) -> str | None:
    clauses: list[str] = []
    if effective_exams:
        quoted = ", ".join(f'"{escape_filter_value(e)}"' for e in effective_exams)
        clauses.append(f"exams IN [{quoted}]")
    if filters.years:
        years_str = ", ".join(str(y) for y in filters.years)
        clauses.append(f"years IN [{years_str}]")
    if filters.topics:
        quoted = ", ".join(f'"{escape_filter_value(t)}"' for t in filters.topics)
        clauses.append(f"topics IN [{quoted}]")
    if filters.difficulties:
        quoted = ", ".join(f'"{escape_filter_value(d)}"' for d in filters.difficulties)
        clauses.append(f"difficulty IN [{quoted}]")
    return " AND ".join(clauses) if clauses else None


def grade_attempt(
    question_row: dict[str, Any],
    answer: dict[str, Any],
) -> tuple[bool, float, dict[str, Any]]:
    q_type = str(question_row["type"]).upper()
    marks = float(question_row["marks"])
    negative_marks = float(question_row["negative_marks"])
    key_status = str(question_row.get("key_status") or "normal")
    raw_options = question_row.get("options") or []
    correct_labels = sorted(str(o["label"]).upper() for o in raw_options if o.get("is_correct"))

    if key_status in ("marks_to_all", "dropped"):
        correct_answer: dict[str, Any] = {"key_status": key_status}
        if q_type == "MCQ" and correct_labels:
            correct_answer["option"] = correct_labels[0]
        elif q_type == "MSQ":
            correct_answer["options"] = correct_labels
        return True, marks, correct_answer

    if q_type == "MCQ":
        selected = str(answer.get("option", "")).strip().upper()
        if not selected:
            raise ValidationFailedError("Please select an option for MCQ.")
        is_correct = len(correct_labels) == 1 and selected == correct_labels[0]
        awarded = marks if is_correct else (-negative_marks if negative_marks > 0 else 0.0)
        return (
            is_correct,
            round(awarded, 2),
            {"option": correct_labels[0] if correct_labels else None},
        )

    if q_type == "MSQ":
        raw_selected = answer.get("options")
        if not isinstance(raw_selected, list) or len(raw_selected) == 0:
            raise ValidationFailedError("Please select at least one option for MSQ.")
        selected_set = sorted(
            {str(opt).strip().upper() for opt in raw_selected if str(opt).strip()}
        )
        is_correct = selected_set == correct_labels
        awarded = marks if is_correct else 0.0
        return is_correct, round(awarded, 2), {"options": correct_labels}

    raw_val = answer.get("value")
    try:
        numeric_val = float(raw_val)
    except (TypeError, ValueError) as exc:
        raise ValidationFailedError("Please enter a valid numeric value.") from exc
    nat_min = question_row.get("nat_min")
    nat_max = question_row.get("nat_max")
    if nat_min is None or nat_max is None:
        raise ValidationFailedError("This NAT question does not have an answer range configured.")
    is_correct = float(nat_min) <= numeric_val <= float(nat_max)
    awarded = marks if is_correct else 0.0
    return is_correct, round(awarded, 2), {"min": float(nat_min), "max": float(nat_max)}


class QuestionService(BaseLogger):
    def __init__(
        self,
        *,
        db: Database,
        repo: QuestionRepository,
        searcher: SearchSearcher,
        index_name: str,
        storage: BaseStorage | None = None,
    ) -> None:
        self._db = db
        self._repo = repo
        self._searcher = searcher
        self._index_name = index_name
        self._storage = storage

    async def list_questions(
        self,
        filters: QuestionListFilters,
        params: PaginationParams,
        current_user: UserOut | None,
    ) -> PaginatedResponse[QuestionListItem]:
        if filters.exams:
            effective_exams = filters.exams
        elif current_user is not None and current_user.preferred_exams:
            effective_exams = tuple(current_user.preferred_exams)
        else:
            effective_exams = ()

        if filters.status in ("solved", "unsolved", "bookmarked"):
            if current_user is None:
                return paginate_response([], total=0, params=params, message="OK")
            ordered_ids, total = await self._repo.list_questions_by_status(
                user_id=current_user.id,
                status=filters.status,
                q=filters.q,
                exams=effective_exams,
                years=filters.years,
                topics=filters.topics,
                difficulties=filters.difficulties,
                limit=params.limit,
                offset=params.offset,
            )
            items = await self._repo.hydrate_questions_by_ids(
                ordered_ids,
                user_id=current_user.id,
            )
            return paginate_response(items, total=total, params=params, message="OK")

        filter_expr = build_filter_expression(filters, effective_exams=effective_exams)
        ordered_ids, total = await self._searcher.search_ids(
            self._index_name,
            query=filters.q,
            filter_expr=filter_expr,
            sort=["q_no:asc"],
            limit=params.limit,
            offset=params.offset,
        )
        items = await self._repo.hydrate_questions_by_ids(
            ordered_ids,
            user_id=current_user.id if current_user is not None else None,
        )
        return paginate_response(items, total=total, params=params, message="OK")

    async def get_question_detail(
        self,
        question_id: UUID,
        current_user: UserOut | None,
    ) -> QuestionDetailOut:
        row = await self._repo.get_question_detail(
            question_id,
            user_id=current_user.id if current_user is not None else None,
        )
        if row is None:
            raise NotFoundError("Question not found.")

        options = [
            QuestionOptionOut(label=str(o["label"]), text_md=str(o["text_md"]))
            for o in (row.get("options") or [])
        ]
        topics = [
            QuestionTopicOut(slug=str(t["slug"]), name=str(t["name"]))
            for t in (row.get("topics") or [])
        ]
        assets: list[QuestionAssetOut] = []
        if self._storage is not None:
            for a in row.get("assets") or []:
                storage_key = a.get("storage_key")
                if not storage_key:
                    continue
                try:
                    url = self._storage.get_url(str(storage_key))
                    assets.append(
                        QuestionAssetOut(
                            id=a.get("id"),
                            kind=str(a["kind"]),
                            url=url,
                            alt_text=str(a["alt_text"]) if a.get("alt_text") else None,
                            position=int(a.get("position") or 0),
                        )
                    )
                except Exception as exc:
                    self.log.warning("asset_url_sign_failed", key=str(storage_key), error=str(exc))

        return QuestionDetailOut(
            id=row["id"],
            q_no=int(row["q_no"]),
            exam=str(row["exam"]) if row["exam"] is not None else None,
            year=int(row["year"]) if row["year"] is not None else None,
            section=str(row["section"]) if row["section"] is not None else None,
            type=str(row["type"]),
            difficulty=str(row["difficulty"]) if row["difficulty"] is not None else None,
            marks=float(row["marks"]),
            negative_marks=float(row["negative_marks"]),
            key_status=str(row.get("key_status") or "normal"),
            statement_md=str(row["statement_md"]),
            options=options,
            assets=assets,
            topics=topics,
            is_bookmarked=bool(row.get("is_bookmarked", False)),
            prev_question_id=row.get("prev_question_id"),
            next_question_id=row.get("next_question_id"),
        )

    async def submit_attempt(
        self,
        *,
        question_id: UUID,
        user_id: UUID,
        payload: AttemptSubmitRequest,
    ) -> AttemptResultOut:
        async with self._db.transaction() as conn:
            row = await self._repo.get_question_detail(question_id, conn=conn)
            if row is None:
                raise NotFoundError("Question not found.")
            is_correct, marks_awarded, correct_answer = grade_attempt(row, payload.answer)
            inserted = await self._repo.insert_attempt(
                user_id=user_id,
                question_id=question_id,
                answer=payload.answer,
                is_correct=is_correct,
                marks_awarded=marks_awarded,
                time_taken_sec=payload.time_taken_sec,
                conn=conn,
            )
            current_streak = await self._repo.upsert_user_streak(
                user_id=user_id,
                conn=conn,
            )
        return AttemptResultOut(
            id=inserted["id"],
            question_id=inserted["question_id"],
            answer=inserted["answer"],
            is_correct=bool(inserted["is_correct"]),
            marks_awarded=float(inserted["marks_awarded"]),
            time_taken_sec=inserted["time_taken_sec"],
            created_at=inserted["created_at"],
            correct_answer=correct_answer if is_correct else {},
            current_streak=current_streak,
        )

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.modules.core.config import get_settings
from backend.modules.core.database import Database
from backend.modules.questions.schemas import QuestionListFilters
from backend.modules.questions.service import build_filter_expression
from backend.modules.search import MeilisearchClient
from backend.modules.utils.pagination import PaginationParams, paginate_response


def test_build_filter_expression_empty() -> None:
    expr = build_filter_expression(QuestionListFilters(), effective_exams=())
    assert expr is None


def test_build_filter_expression_combines_clauses() -> None:
    filters = QuestionListFilters(
        years=(2025, 2026),
        topics=("prob", "la"),
        difficulties=("easy", "medium"),
    )
    expr = build_filter_expression(filters, effective_exams=("GATE_DA",))
    assert expr == (
        'exams IN ["GATE_DA"] AND years IN [2025, 2026] '
        'AND topics IN ["prob", "la"] AND difficulty IN ["easy", "medium"]'
    )


def test_paginate_response_computes_has_more() -> None:
    params = PaginationParams(limit=2, offset=0)
    page = paginate_response(["a", "b"], total=5, params=params)
    assert page.meta.total == 5
    assert page.meta.limit == 2
    assert page.meta.offset == 0
    assert page.meta.has_more is True

    last = paginate_response(["e"], total=5, params=PaginationParams(limit=2, offset=4))
    assert last.meta.has_more is False


@pytest.mark.integration
def test_questions_list_sync_search_filter_and_order() -> None:
    Database.reset_instance()
    MeilisearchClient.reset_instance()
    settings = get_settings()
    app = create_app(settings)

    with TestClient(app) as client:
        res = client.get("/questions", params={"limit": 10, "offset": 0})
        assert res.status_code == 200
        body = res.json()
        assert body["success"] is True
        assert body["meta"]["total"] == 195
        assert body["meta"]["limit"] == 10
        assert body["meta"]["offset"] == 0
        assert body["meta"]["has_more"] is True

        items = body["items"]
        assert len(items) == 10
        q_nos = [item["q_no"] for item in items]
        assert q_nos == sorted(q_nos)
        first = items[0]
        assert first["status"] == "uncompleted"
        assert "marks" in first
        assert "negative_marks" in first
        assert "type" in first
        assert "topics" in first

        filtered = client.get(
            "/questions",
            params={"exam": "GATE_DA", "year": 2026, "topic": "la", "limit": 50},
        )
        assert filtered.status_code == 200
        f_body = filtered.json()
        assert f_body["meta"]["total"] > 0
        f_q_nos = [item["q_no"] for item in f_body["items"]]
        assert f_q_nos == sorted(f_q_nos)

        searched = client.get("/questions", params={"q": "eigenvalue", "limit": 20})
        assert searched.status_code == 200
        s_body = searched.json()
        assert s_body["meta"]["total"] > 0
        s_q_nos = [item["q_no"] for item in s_body["items"]]
        assert s_q_nos == sorted(s_q_nos)

        summary = client.get("/dashboard/summary", params={"exam": "GATE_DA"})
        assert summary.status_code == 200
        d_body = summary.json()["data"]
        assert d_body["total_questions"] == 195
        assert d_body["total_solved"] == 0
        assert d_body["solved_percentage"] == 0.0
        by_diff = d_body["by_difficulty"]
        assert (
            by_diff["easy"]["total"] + by_diff["medium"]["total"] + by_diff["hard"]["total"] == 195
        )
        summary = client.get("/dashboard/summary", params={"exam": "GATE_DA"})
        assert summary.status_code == 200
        d_body = summary.json()["data"]
        assert d_body["total_questions"] == 195
        assert d_body["total_solved"] == 0
        assert d_body["solved_percentage"] == 0.0
        by_diff = d_body["by_difficulty"]
        assert (
            by_diff["easy"]["total"] + by_diff["medium"]["total"] + by_diff["hard"]["total"] == 195
        )

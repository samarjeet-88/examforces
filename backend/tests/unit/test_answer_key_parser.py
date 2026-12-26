from decimal import Decimal
from pathlib import Path
from uuid import UUID

from backend.modules.pipeline.key_parser import parse_answer_key_row
from backend.modules.pipeline.service import discover_da_papers, replace_figure_placeholders


def test_parse_mcq_msq_nat_mta_dropped() -> None:
    mcq = parse_answer_key_row(["1", "MCQ", "GA", "B", "1"])
    assert mcq is not None
    assert mcq.correct_labels == ["B"]
    assert mcq.marks == Decimal("1")

    msq = parse_answer_key_row(["12", "MSQ", "DA", "A;C;D", "2"])
    assert msq is not None
    assert msq.correct_labels == ["A", "C", "D"]

    nat = parse_answer_key_row(["40", "NAT", "DA", "1.25 to 1.35", "2"])
    assert nat is not None
    assert nat.nat_min == Decimal("1.25")
    assert nat.nat_max == Decimal("1.35")

    mta = parse_answer_key_row(["55", "MCQ", "DA", "MTA", "2"])
    assert mta is not None
    assert mta.key_status == "marks_to_all"

    dropped = parse_answer_key_row(["56", "NAT", "DA", "DROPPED", "1"])
    assert dropped is not None
    assert dropped.key_status == "dropped"

    nat_colon = parse_answer_key_row(["47", "NAT", "CS-2", "8.2 : 8.3", "2"])
    assert nat_colon is not None
    assert nat_colon.section == "CS"
    assert nat_colon.nat_min == Decimal("8.2")
    assert nat_colon.nat_max == Decimal("8.3")

    old_2014 = parse_answer_key_row(["CS", "55", "1.6 to 1.6", "2"])
    assert old_2014 is not None
    assert old_2014.section == "CS"
    assert old_2014.question_type == "NAT"
    assert old_2014.nat_min == Decimal("1.6")

    old_2011 = parse_answer_key_row(["CS", "1", "C", "B", "A", "C"])
    assert old_2011 is not None
    assert old_2011.question_number == 1
    assert old_2011.correct_labels == ["C"]


def test_discover_da_papers_pairs_keys_by_year() -> None:
    papers_dir = Path("DAPREVIOUSYEAR")
    if not papers_dir.exists():
        return
    specs = discover_da_papers(papers_dir)
    by_year = {spec.year: spec for spec in specs}
    assert set(by_year.keys()) >= {2024, 2025, 2026}
    assert by_year[2025].answer_key_path.name == "DA_Keys_2025.pdf"


def test_replace_figure_placeholders() -> None:
    u1 = UUID("01940000-0000-7000-8000-000000000001")
    u2 = UUID("01940000-0000-7000-8000-000000000002")
    text = "See ![tree](figure:1) and ![plot](figure:2) and ![missing](figure:3)"
    updated = replace_figure_placeholders(text, {1: u1, 2: u2})
    assert updated == f"See ![tree](asset:{u1}) and ![plot](asset:{u2}) and ![missing](figure:3)"

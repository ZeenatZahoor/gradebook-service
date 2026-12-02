"""Tests for pct(), the percentage calculation."""

from typing import Any

import pytest

import gradebook


@pytest.mark.parametrize(
    ("scores", "expected"),
    [
        pytest.param({}, "0", id="no-marks"),
        pytest.param({"A1": 15}, "7.5", id="A1-15"),
        pytest.param({"A1": 20}, "10.0", id="A1-20"),
        pytest.param({"A1": 0}, "0.0", id="A1-0"),
        pytest.param({"A1": 15, "A2": 40}, "31.5", id="A1-15-and-A2-40"),
    ],
)
def test_pct_is_the_weighted_percentage_of_the_marks(
    state: dict[str, Any], scores: dict[str, int], expected: str
) -> None:
    for assessment, score in scores.items():
        state["marks"].append(
            {"student": "S1", "assessment": assessment, "score": score, "at": "2026-10-12 09:00:00"}
        )

    result = gradebook.pct(state, "S1")

    assert result == expected


def test_mark_for_an_assessment_that_does_not_exist_is_ignored(
    state: dict[str, Any],
) -> None:
    state["marks"].append(
        {"student": "S1", "assessment": "NOPE", "score": 15, "at": "2026-10-12 09:00:00"}
    )

    result = gradebook.pct(state, "S1")

    assert result == "0"


def test_pct_reads_marks_from_the_state_it_is_given(state: dict[str, Any]) -> None:
    state["marks"].append(
        {"student": "S1", "assessment": "A1", "score": 15, "at": "2026-10-12 09:00:00"}
    )

    result = gradebook.pct(state, "S1")

    assert result == "7.5"


def gradebook_with_one_mark(score: float) -> dict[str, Any]:
    """A separate gradebook each time: student S1, assessment A1 and one mark."""
    return {
        "students": {"S1": {"id": "S1", "name": "Ayesha", "joined": "2026-10-12 09:00:00"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz 1", "weight": 10.0, "total": 20.0}},
        "marks": [
            {"student": "S1", "assessment": "A1", "score": score, "at": "2026-10-12 09:00:00"}
        ],
    }


def test_two_states_with_the_same_student_id_give_independent_results() -> None:
    first_state = gradebook_with_one_mark(15.0)
    second_state = gradebook_with_one_mark(20.0)

    assert gradebook.pct(first_state, "S1") == "7.5"
    assert gradebook.pct(second_state, "S1") == "10.0"

    # Asking about one gradebook changes neither it nor the other one.
    assert gradebook.pct(first_state, "S1") == "7.5"
    assert first_state == gradebook_with_one_mark(15.0)
    assert second_state == gradebook_with_one_mark(20.0)

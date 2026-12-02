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

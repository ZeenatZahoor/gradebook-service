"""Tests for pct(), the percentage calculation."""

from typing import Any

import gradebook


def test_student_with_no_marks_gives_zero(loaded: dict[str, Any]) -> None:
    result = gradebook.pct("S1")

    assert result == "0"


def test_one_mark_of_fifteen_on_a_quiz_out_of_twenty_gives_seven_point_five(
    loaded: dict[str, Any],
) -> None:
    loaded["marks"].append(
        {"student": "S1", "assessment": "A1", "score": 15, "at": "2026-10-12 09:00:00"}
    )

    result = gradebook.pct("S1")

    assert result == "7.5"


def test_mark_for_an_assessment_that_does_not_exist_is_ignored(
    loaded: dict[str, Any],
) -> None:
    loaded["marks"].append(
        {"student": "S1", "assessment": "NOPE", "score": 15, "at": "2026-10-12 09:00:00"}
    )

    result = gradebook.pct("S1")

    assert result == "0"

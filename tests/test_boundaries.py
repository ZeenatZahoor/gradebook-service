"""Boundary tests: just inside, exactly on the edge, and just outside each limit."""

from typing import Any
from unittest.mock import Mock

import pytest

from errors import ValidationError
from gradebook import add_mark
from models import Mark, parse_assessment

FROZEN_TIME = "2026-10-12 09:00:00"


def frozen_clock() -> str:
    return FROZEN_TIME


def assessment_payload(weight: str = "10", total: str = "20") -> dict[str, str]:
    return {"id": "A9", "title": "Edge case", "weight": weight, "total": total}


@pytest.mark.parametrize(
    "weight",
    [pytest.param("0", id="weight-0"), pytest.param("100", id="weight-100")],
)
def test_weight_on_the_edge_is_accepted(weight: str) -> None:
    assessment = parse_assessment(assessment_payload(weight=weight))

    assert assessment.weight == float(weight)


@pytest.mark.parametrize(
    "weight",
    [pytest.param("-0.01", id="weight-minus-0.01"), pytest.param("100.01", id="weight-100.01")],
)
def test_weight_just_outside_is_rejected(weight: str) -> None:
    with pytest.raises(ValidationError):
        parse_assessment(assessment_payload(weight=weight))


def test_total_just_above_zero_is_accepted() -> None:
    assert parse_assessment(assessment_payload(total="0.01")).total == 0.01


def test_total_of_zero_is_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_assessment(assessment_payload(total="0"))


@pytest.mark.parametrize(
    "score",
    [pytest.param(0.0, id="score-0"), pytest.param(20.0, id="score-20")],
)
def test_score_on_the_edge_of_a_total_of_20_is_accepted(state: dict[str, Any], score: float) -> None:
    add_mark(state, Mark("S1", "A1", score), frozen_clock, Mock())

    assert state["marks"][0]["score"] == score


@pytest.mark.parametrize(
    "score",
    [pytest.param(-0.01, id="score-minus-0.01"), pytest.param(20.01, id="score-20.01")],
)
def test_score_just_outside_is_rejected_and_nothing_is_stored(
    state: dict[str, Any], score: float
) -> None:
    save = Mock()

    with pytest.raises(ValidationError):
        add_mark(state, Mark("S1", "A1", score), frozen_clock, save)

    assert state["marks"] == []
    save.assert_not_called()

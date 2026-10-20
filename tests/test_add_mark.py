"""Tests for add_mark(): a stub clock, a fake gradebook and a mock save."""

from typing import Any
from unittest.mock import Mock

import pytest

from errors import NotFoundError, ValidationError
from gradebook import add_mark
from models import Mark

FROZEN_TIME = "2026-10-12 09:00:00"


def frozen_clock() -> str:
    """A stub clock: it always answers the same time."""
    return FROZEN_TIME


def test_valid_mark_is_stored_with_the_time(state: dict[str, Any]) -> None:
    mark = Mark(student="S1", assessment="A1", score=15.0)

    add_mark(state, mark, frozen_clock, Mock())

    assert state["marks"] == [
        {"student": "S1", "assessment": "A1", "score": 15.0, "at": FROZEN_TIME}
    ]


def test_valid_mark_calls_save_exactly_once(state: dict[str, Any]) -> None:
    mark = Mark(student="S1", assessment="A1", score=15.0)
    save = Mock()

    add_mark(state, mark, frozen_clock, save)

    save.assert_called_once_with()


@pytest.mark.parametrize(
    ("mark", "error"),
    [
        pytest.param(Mark("NOPE", "A1", 5.0), NotFoundError, id="unknown-student"),
        pytest.param(Mark("S1", "NOPE", 5.0), NotFoundError, id="unknown-assessment"),
        pytest.param(Mark("S1", "A1", 25.0), ValidationError, id="score-above-total"),
    ],
)
def test_rejected_mark_changes_nothing(
    state: dict[str, Any], mark: Mark, error: type[Exception]
) -> None:
    save = Mock()

    with pytest.raises(error):
        add_mark(state, mark, frozen_clock, save)

    assert state["marks"] == []
    save.assert_not_called()

def test_second_mark_for_the_same_assessment_replaces_the_first(state: dict[str, Any]) -> None:
    add_mark(state, Mark("S1", "A1", 5.0), frozen_clock, Mock())
    add_mark(state, Mark("S1", "A1", 18.0), frozen_clock, Mock())

    assert len(state["marks"]) == 1
    assert state["marks"][0]["score"] == 18.0

"""Tests for add_assessment(): the state fixture as a fake gradebook and Mock() as save."""

from typing import Any
from unittest.mock import Mock

import pytest

from errors import ConflictError, ValidationError
from gradebook import add_assessment
from models import Assessment


def test_valid_assessment_is_stored_and_saved_once(state: dict[str, Any]) -> None:
    save = Mock()

    add_assessment(state, Assessment("A3", "Project", 40.0, 100.0), save)

    assert state["assessments"]["A3"] == {
        "id": "A3",
        "title": "Project",
        "weight": 40.0,
        "total": 100.0,
    }
    save.assert_called_once_with()


def test_assessment_that_pushes_the_total_above_100_is_rejected(state: dict[str, Any]) -> None:
    save = Mock()

    with pytest.raises(ValidationError):
        add_assessment(state, Assessment("A3", "Project", 60.5, 100.0), save)

    assert "A3" not in state["assessments"]
    save.assert_not_called()


def test_assessment_with_an_existing_id_is_a_conflict(state: dict[str, Any]) -> None:
    save = Mock()

    with pytest.raises(ConflictError):
        add_assessment(state, Assessment("A1", "Quiz 1 again", 5.0, 20.0), save)

    assert state["assessments"]["A1"]["title"] == "Quiz 1"
    save.assert_not_called()


def failing_save() -> None:
    raise OSError("disk full")


def test_failed_save_leaves_no_trace(state: dict[str, Any]) -> None:
    with pytest.raises(OSError):
        add_assessment(state, Assessment("A3", "Final", 10.0, 50.0), failing_save)

    assert "A3" not in state["assessments"]

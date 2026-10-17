"""Fixtures shared by all gradebook tests."""

from typing import Any

import pytest

import gradebook


@pytest.fixture
def state() -> dict[str, Any]:
    """A small gradebook: student S1, assessments A1 and A2, and no marks."""
    return {
        "students": {
            "S1": {"id": "S1", "name": "Ayesha", "joined": "2026-10-12 09:00:00"},
        },
        "assessments": {
            "A1": {"id": "A1", "title": "Quiz 1", "weight": 10.0, "total": 20.0},
            "A2": {"id": "A2", "title": "Midterm", "weight": 30.0, "total": 50.0},
        },
        "marks": [],
    }


@pytest.fixture
def loaded(state: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """The state fixture, installed as the service's gradebook.STATE."""
    monkeypatch.setattr(gradebook, "STATE", state)
    return state

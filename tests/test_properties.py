"""A property-based test: hypothesis makes up the marks and hunts for a counterexample."""

from typing import Any
from unittest.mock import Mock, patch

from hypothesis import given
from hypothesis import strategies as st

import gradebook
from gradebook import add_mark
from models import Mark


def fresh_state() -> dict[str, Any]:
    """hypothesis cannot use per-test fixtures, so the gradebook is built here."""
    return {
        "students": {"S1": {"id": "S1", "name": "Ayesha", "joined": "2026-10-12 09:00:00"}},
        "assessments": {"A1": {"id": "A1", "title": "Quiz 1", "weight": 10.0, "total": 20.0}},
        "marks": [],
    }


@given(scores=st.lists(st.integers(min_value=0, max_value=20), min_size=1, max_size=5))
def test_percentage_never_exceeds_the_weight_of_the_only_assessment(scores: list[int]) -> None:
    state = fresh_state()
    for score in scores:
        add_mark(state, Mark("S1", "A1", float(score)), lambda: "2026-10-12 09:00:00", Mock())

    with patch.object(gradebook, "STATE", state):
        assert float(gradebook.pct(state, "S1")) <= 10

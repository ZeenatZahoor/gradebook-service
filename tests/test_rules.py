"""Tests for the total-weight rule, written test-first (Lab 5)."""

import pytest

from errors import ValidationError
from rules import ensure_weight_fits


def test_first_assessment_of_weight_fifty_fits() -> None:
    ensure_weight_fits([], 50)


def test_sixty_plus_fifty_is_rejected_and_the_message_names_the_limit() -> None:
    with pytest.raises(ValidationError) as exc:
        ensure_weight_fits([60], 50)

    assert "100" in str(exc.value)


def test_sixty_plus_forty_fits_because_exactly_100_is_allowed() -> None:
    ensure_weight_fits([60], 40)


def test_weights_that_add_up_to_100_on_paper_fit() -> None:
    ensure_weight_fits([9.3, 27.3, 33.7], 29.7)

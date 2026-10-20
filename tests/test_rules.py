"""Tests for the total-weight rule, written test-first (Lab 5)."""

from rules import ensure_weight_fits


def test_first_assessment_of_weight_fifty_fits() -> None:
    ensure_weight_fits([], 50)

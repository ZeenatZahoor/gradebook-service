"""Business rules of the gradebook that do not belong to a single model."""

from collections.abc import Iterable

from errors import ValidationError

MAX_TOTAL_WEIGHT = 100.0
# Float sums such as 9.3 + 27.3 + 33.7 + 29.7 land a hair above 100,
# so the comparison allows a tiny tolerance.
TOLERANCE = 1e-9


def ensure_weight_fits(existing_weights: Iterable[float], new_weight: float) -> None:
    """Raise ValidationError if adding new_weight would push the total weight above 100."""
    total = sum(existing_weights) + new_weight

    if total > MAX_TOTAL_WEIGHT + TOLERANCE:
        raise ValidationError(
            f"weight: total would be {total:g}, which is more than {MAX_TOTAL_WEIGHT:g}"
        )

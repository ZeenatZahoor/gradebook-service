import os

PASS_MARK = 50


def letter(percentage: float) -> str:
    """Grade a percentage from 0 to 100: return A, B, C or F."""
    if percentage >= 80:
        return "A"
    if percentage >= 65:
        return "B"
    if percentage >= PASS_MARK:
        return "C"
    return "F"


def passed(percentage: float) -> bool:
    """True from the pass mark upward."""
    return percentage >= PASS_MARK


def add_bonus(percentage: float, bonus: float) -> float:
    """Add a bonus to a percentage; the result is never more than 100."""
    return min(percentage + bonus, 100)

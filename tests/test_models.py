import pytest

from errors import ValidationError
from models import parse_assessment, parse_mark, parse_number, parse_student


def test_numeric_string_is_accepted() -> None:
    result = parse_number("10", "score")
    assert result == 10.0


def test_text_is_rejected_as_number() -> None:
    with pytest.raises(ValidationError):
        parse_number("abc", "score")


def test_bool_is_rejected_as_number() -> None:
    with pytest.raises(ValidationError):
        parse_number(True, "score")


def test_nan_is_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_number(float("nan"), "score")


def test_zero_total_is_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_assessment(
            {
                "id": "A1",
                "title": "Quiz 1",
                "weight": "10",
                "total": "0",
            }
        )


def test_negative_score_is_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_mark(
            {
                "student": "S1",
                "assessment": "A1",
                "score": "-1",
            }
        )


def test_missing_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_student(
            {
                "id": "S1",
            }
        )


def test_payload_that_is_not_dict_is_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_student(5)


def test_valid_assessment_is_parsed() -> None:
    assessment = parse_assessment(
        {
            "id": "A1",
            "title": "Quiz 1",
            "weight": "25",
            "total": "50",
        }
    )

    assert assessment.id == "A1"
    assert assessment.title == "Quiz 1"
    assert assessment.weight == 25.0
    assert assessment.total == 50.0
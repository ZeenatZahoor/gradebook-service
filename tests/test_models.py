import pytest

from errors import ValidationError
from models import parse_assessment, parse_mark, parse_number, parse_student


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        pytest.param("15", 15.0, id="numeric-string"),
        pytest.param(15, 15.0, id="int"),
        pytest.param("2.5", 2.5, id="decimal-string"),
    ],
)
def test_good_number_is_accepted(raw: object, expected: float) -> None:
    assert parse_number(raw, "score") == expected


@pytest.mark.parametrize(
    "raw",
    [
        pytest.param("abc", id="text"),
        pytest.param(True, id="bool"),
        pytest.param(None, id="none"),
        pytest.param([], id="list"),
        pytest.param("nan", id="nan"),
        pytest.param("inf", id="inf"),
    ],
)
def test_bad_number_is_rejected(raw: object) -> None:
    with pytest.raises(ValidationError):
        parse_number(raw, "score")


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

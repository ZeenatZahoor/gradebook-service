import pytest

from ranking import class_average, honour_list, top_student


def test_normal_class() -> None:
    marks = {"Ayesha": 84.0, "Bilal": 40.0}
    assert top_student(marks) == "Ayesha"
    assert class_average(marks) == 62.0
    assert honour_list("Ayesha") == ["Ayesha"]


def test_top_student_with_zero_percent() -> None:
    assert top_student({"Ayesha": 0.0}) == "Ayesha"


def test_empty_class_is_rejected() -> None:
    with pytest.raises(ValueError, match="empty class"):
        top_student({})
    with pytest.raises(ValueError, match="empty class"):
        class_average({})

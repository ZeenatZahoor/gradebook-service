from attendance import can_sit_exam


def test_75_percent_can_sit_the_exam() -> None:
    assert can_sit_exam(75)


def test_just_under_75_percent_cannot() -> None:
    assert not can_sit_exam(74.9)

from result import add_bonus, letter, passed


def test_letters() -> None:
    assert letter(90) == "A"
    assert letter(70) == "B"
    assert letter(55) == "C"
    assert letter(10) == "F"


def test_boundaries() -> None:
    assert letter(80) == "A"
    assert letter(79.9) == "B"
    assert letter(65) == "B"
    assert letter(64.9) == "C"
    assert letter(50) == "C"
    assert letter(49.9) == "F"


def test_passed() -> None:
    assert passed(50)
    assert passed(100)
    assert not passed(49.9)
    assert not passed(0)


def test_add_bonus() -> None:
    assert add_bonus(70, 5) == 75
    assert add_bonus(98, 5) == 100
    assert add_bonus(100, 0) == 100

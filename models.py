import math
from dataclasses import dataclass
from typing import cast

from errors import ValidationError


@dataclass(frozen=True)
class Student:
    id: str
    name: str

    def __post_init__(self) -> None:
        if not self.id:
            raise ValidationError("id: cannot be empty")
        if not self.name:
            raise ValidationError("name: cannot be empty")


@dataclass(frozen=True)
class Assessment:
    id: str
    title: str
    weight: float
    total: float

    def __post_init__(self) -> None:
        if not self.id:
            raise ValidationError("id: cannot be empty")
        if not self.title:
            raise ValidationError("title: cannot be empty")
        if self.weight < 0 or self.weight > 100:
            raise ValidationError("weight: must be between 0 and 100")
        if self.total <= 0:
            raise ValidationError("total: must be above 0")


@dataclass(frozen=True)
class Mark:
    student: str
    assessment: str
    score: float

    def __post_init__(self) -> None:
        if self.score < 0:
            raise ValidationError("score: cannot be negative")


def parse_number(raw: object, field: str) -> float:
    if isinstance(raw, bool):
        raise ValidationError(f"{field}: must be a number")

    if isinstance(raw, (int, float)):
        value = float(raw)
    elif isinstance(raw, str):
        try:
            value = float(raw)
        except ValueError:
            raise ValidationError(f"{field}: must be a number") from None
    else:
        raise ValidationError(f"{field}: must be a number")

    if not math.isfinite(value):
        raise ValidationError(f"{field}: must be finite")

    return value


def parse_text(raw: object, field: str) -> str:
    if not isinstance(raw, str):
        raise ValidationError(f"{field}: must be text")

    value = raw.strip()

    if not value:
        raise ValidationError(f"{field}: cannot be empty")

    return value


def require_payload(payload: object) -> dict[str, object]:
    if not isinstance(payload, dict):
        raise ValidationError("payload: must be an object")

    return cast(dict[str, object], payload)


def require_field(data: dict[str, object], field: str) -> object:
    if field not in data:
        raise ValidationError(f"{field}: field is required")

    return data[field]


def parse_student(payload: object) -> Student:
    data = require_payload(payload)

    return Student(
        id=parse_text(require_field(data, "id"), "id"),
        name=parse_text(require_field(data, "name"), "name"),
    )


def parse_assessment(payload: object) -> Assessment:
    data = require_payload(payload)

    return Assessment(
        id=parse_text(require_field(data, "id"), "id"),
        title=parse_text(require_field(data, "title"), "title"),
        weight=parse_number(require_field(data, "weight"), "weight"),
        total=parse_number(require_field(data, "total"), "total"),
    )


def parse_mark(payload: object) -> Mark:
    data = require_payload(payload)

    return Mark(
        student=parse_text(require_field(data, "student"), "student"),
        assessment=parse_text(
            require_field(data, "assessment"),
            "assessment",
        ),
        score=parse_number(require_field(data, "score"), "score"),
    )
import json
from collections.abc import Callable
from typing import Any


def to_csv(rows: list[dict[str, Any]]) -> str:
    lines = ["id,name,percentage"]
    for row in rows:
        lines.append(f"{row['id']},{row['name']},{row['percentage']}")
    return "\n".join(lines) + "\n"


def to_json(rows: list[dict[str, Any]]) -> str:
    return json.dumps(rows, indent=2) + "\n"


def to_text(rows: list[dict[str, Any]]) -> str:
    return "".join(f"{row['id']} {row['name']} {row['percentage']}\n" for row in rows)


FORMATTERS: dict[str, Callable[[list[dict[str, Any]]], str]] = {
    "csv": to_csv,
    "json": to_json,
    "text": to_text,
}


def render(rows: list[dict[str, Any]], fmt: str) -> str:
    """Turn the rows into text in the format named by fmt."""
    if fmt not in FORMATTERS:
        raise ValueError(f"unknown format: {fmt}")
    return FORMATTERS[fmt](rows)


def write_file(path: str, text: str) -> None:
    with open(path, "w", encoding="utf8") as f:
        f.write(text)


def export_report(
    rows: list[dict[str, Any]],
    fmt: str,
    path: str,
    write: Callable[[str, str], None] = write_file,
) -> None:
    """Render the rows and hand the text to write; a test can pass its own writer."""
    write(path, render(rows, fmt))

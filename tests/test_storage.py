"""Tests for load() and save(), using a real file in a temporary folder."""

import json
from pathlib import Path
from typing import Any

import pytest

import gradebook


@pytest.fixture
def data_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point gradebook.DATA at a file inside a fresh temporary folder."""
    path = tmp_path / "gradebook.json"
    monkeypatch.setattr(gradebook, "DATA", str(path))
    return path


def test_saved_gradebook_loads_back_unchanged(
    data_file: Path, state: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    state["marks"].append(
        {"student": "S1", "assessment": "A1", "score": 15.0, "at": "2026-10-12 09:00:00"}
    )
    monkeypatch.setattr(gradebook, "STATE", state)

    gradebook.save()
    monkeypatch.setattr(gradebook, "STATE", {})
    gradebook.load()

    assert gradebook.STATE == state


def test_load_with_no_file_gives_an_empty_gradebook(
    data_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gradebook, "STATE", {})

    gradebook.load()

    assert gradebook.STATE == {"students": {}, "assessments": {}, "marks": []}


def test_load_of_a_broken_file_raises_json_decode_error(data_file: Path) -> None:
    data_file.write_text("{bad", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        gradebook.load()

# AI usage - Lab 08

An AI coding assistant (Claude Code) was used in this lab to help write and fix the code and the tests.

## What the assistant generated

- The three new tests, the change of `pct(sid)` to `pct(state, sid)` with its callers, and the Lab 08 notes.

## What I checked

- Every `pct()` caller passes a state: `rg -n "pct\(" gradebook.py tests` before and after the change.
- The `GET /report` test passes before and after the change, so the response is the same.
- `pytest -q` (55 passed), `ruff check .` and `mypy gradebook.py` are clean.

## What I rejected

- An optional `state` parameter that falls back to the global `STATE`: the hidden dependency would stay.
- Changing `"0"` to `"0.0"` for a student with no marks: that changes the HTTP response, so it is left for separate work.

# AI usage - Lab 07

An AI coding assistant (Claude Code) was used in this lab to carry out the refactoring steps and to run the tests and checks. The three sections are filled in at the end of the lab.

## What AI generated

- Nothing yet: only the two handout files have been added.

## What I checked

- Nothing yet.

## What I rejected and why

- Nothing yet.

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

An AI coding assistant (Claude Code) was used in this lab to carry out the refactoring steps and to run the tests and checks.

## What AI generated

- The refactored `report.py`: the renames, `weighted_score`, `letter_grade`, the constants `GRADE_A`, `GRADE_B`, `GRADE_C` and the f-strings.
- The smells table in `NOTES.md`.

## What I checked

- `pytest` after every step: 59 passed each time, and a step was committed only when it was green.
- The tests were never changed: `git log --oneline -- tests/test_report.py` shows one commit.
- `ruff check .` and `mypy report.py` are clean.

## What I rejected and why

- Writing `weighted_score` as `sum(...)` over the marks: for a student with no marks `sum` gives the integer `0`, the report would print `0` instead of `0.0`, and `test_student_without_marks_scores_zero` would fail. The loop that starts at `0.0` was kept.
- Rounding inside `weighted_score`: the class average is worked out from the unrounded scores, so rounding early could change it.
- Replacing the `if / elif` chain in `letter_grade` with a lookup table: the task only asks to move the chain and name the numbers.

# AI usage - Lab 9

An AI coding assistant (Claude Code) was used in this lab to carry out the design steps and to run the tests and checks. The three sections are filled in at the end of the lab.

## What AI generated

- Nothing yet: only the two handout files have been added.

## What I checked

- Nothing yet.

## What I rejected

- Nothing yet.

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

An AI coding assistant (Claude Code) was used in this lab to carry out the design steps and to run the tests and checks.

## What AI generated

- The changes to `export.py`: `to_csv`, `to_json`, `FORMATTERS`, `render`, `to_text`, `write_file` and the `write` parameter of `export_report`.
- The three new tests in `tests/test_export.py` and the Lab 9 section of `NOTES.md`.

## What I checked

- `pytest` after every task, and a task was committed only when it was green; the final run is 65 passed.
- `test_text_export` was seen to fail first, with `ValueError: unknown format: text`.
- `git diff --stat export.py` for the text format shows 5 insertions and no deletions.
- The three handout tests were not changed: `tests/test_export.py` has only insertions since it was added.
- `ruff check .` and `mypy export.py tests` are clean.

## What I rejected

- An abstract class `Formatter` with one subclass per format: three classes with one method each and no data, where three functions do the same job.
- Writing `to_csv` with the `csv` module: its writer ends lines with `\r\n` by default, so the output would change and `test_csv_export` would fail.
- A writer class in place of the `write` parameter: one function is all `export_report` needs.

# AI usage - Lab 10

An AI coding assistant (Claude Code) was used in this lab to carry out the Git steps, to write the small code changes and tests, and to run the checks.

## What AI generated

- The changes to `result.py` (`PASS_MARK`, `passed`, `add_bonus`, the merged docstring) and the tests in `tests/test_result.py`.
- `tests/test_attendance.py` and the one-character fix in `attendance.py`.
- `REVIEW.md`, the fixes in `ranking.py` and the new tests in `tests/test_ranking.py`.
- The Lab 10 section of `NOTES.md`.
- `ranking.py` itself came from the handout, which says it was written by an AI assistant.

## What I checked

- `pytest` before every commit; the final run is 76 passed.
- The first bad commit was found by `git bisect run`, not by reading `make_history.py`: `c28c7d4` "Tidy can_sit_exam".
- Every problem in `REVIEW.md` was confirmed by calling the function, and each one has a test that failed before the fix.
- `ruff check .` and `mypy result.py attendance.py ranking.py tests` are clean.
- `bonus` was rebased before anything was pushed.

## What I rejected

- Rewriting `top_student` with `max()`: it is shorter, but it would have fixed the zero case and the empty case in one step, so the empty-class test could not have been seen to fail first.
- Letting `class_average` return `0.0` for an empty class: rule 2 asks for `ValueError`.
- Committing `make_history.py`: the handout says not to.

# AI usage - Lab 11

An AI coding assistant (Claude Code) was used in this lab to run the commands, to write the project files and the notes, and to run the checks.

## What AI generated

- `pyproject.toml` (the handout text with the list of modules and the dev tools adjusted), `.gitattributes`, the new lines in `.gitignore` and the Setup section of `README.md`.
- The Lab 11 section of `NOTES.md`.
- The one-line change in `gradebook.py` to `datetime.UTC`.
- `lock.py` is the handout file, unchanged.

## What I checked

- After `.venv` was deleted and rebuilt from `requirements.txt`, `python lock.py` and `git diff requirements.txt` printed nothing.
- The drift to `pytest==8.0.0` showed as one changed line in `git diff`, and was undone.
- The wheel was installed in a clean environment outside the project and `result.letter(70)` printed `B` from the installed copy.
- The five README commands were followed on a fresh clone and `pytest` passed there.
- `pytest` before every commit; `ruff check .` and `mypy lock.py result.py attendance.py ranking.py export.py tests` are clean.

## What I rejected

- Only the four dev tools of the handout: `tests/test_properties.py` needs `hypothesis`, so a rebuilt environment without it would fail. `hypothesis` and `coverage` were added to `dev`.
- Silencing ruff's new `UP017` message with a `noqa` comment: the code was changed instead.
- Committing `dist` or `.venv`: both can be made again from what is in Git.

# AI usage - Lab 12

An AI coding assistant (Claude Code) was used in this lab.

## What AI generated

- The workflow file `.github/workflows/ci.yml` and its changes (quality gates, matrix, pip cache), following the handout.
- The Git commands, the pull requests and the branch protection rule (set through the GitHub API with the same settings as in Section 4 of the handout).
- The Lab 12 notes in `NOTES.md`.

## What I checked

- `pytest`, `ruff check .` and `mypy` passed locally before every push.
- Every run was read on the Actions page: its result, its jobs and the time of its steps. The numbers in the notes are taken from the runs.
- The log of the red run was read to find the failing step and its error line, and the logs of the two cache runs to see "pip cache is not found" and "Cache restored successfully".
- The rule on `main` was tested: the red pull request could not be merged and a direct push of it was refused.

## What I rejected

- Newer versions of the two actions: the workflow keeps `actions/checkout@v4` and `actions/setup-python@v5` as in the handout.
- One step went wrong and is written down in the notes instead of hidden: the test push `git push origin ci:main` was accepted and merged pull request #1 early.

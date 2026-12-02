# AI usage - Lab 08

An AI coding assistant (Claude Code) was used throughout this lab. It wrote the changes and ran the commands; the evidence for every check below is the terminal output in the lab report.

## What the assistant generated

- The characterisation test `test_report_lists_students_and_percentages_in_insertion_order` in `tests/test_http.py`.
- The tests `test_pct_reads_marks_from_the_state_it_is_given` and `test_two_states_with_the_same_student_id_give_independent_results` (with its helper `gradebook_with_one_mark`) in `tests/test_pct.py`.
- The change of `pct(sid)` to `pct(state, sid)` in `gradebook.py`, and the two route calls `pct(STATE, sid)`.
- The updates to the existing tests: `loaded` replaced by `state` in `tests/test_pct.py`, and `patch.object` removed from `tests/test_properties.py`.
- The Lab 08 section of `NOTES.md`, this file, and the commit messages.

## What I checked

- The `/report` test was run before `gradebook.py` was changed (53 passed) and again after every step; it passes unchanged, so the HTTP response is the same.
- The new `pct(state, "S1")` test was seen to fail first, with `TypeError: pct() takes 1 positional argument but 2 were given`.
- Every caller was updated: `rg -n "pct\(" gradebook.py tests` was run before and after the change. After changing only `gradebook.py`, exactly the 7 tests that still used the old call failed, which matches the caller list.
- `git diff` of `tests/test_pct.py` shows that only the fixture name and the call changed; the expected values are the same.
- The property test passes without `patch.object`, and the isolation test passes without touching `gradebook.STATE`.
- Final run: `pytest -q` 55 passed, `ruff check .` and `mypy gradebook.py` clean.

## What I rejected

- Keeping the old call working with an optional parameter that falls back to the global `STATE`: the hidden dependency would still be there, and a caller that forgot to pass the state would not fail.
- Changing `"0"` to `"0.0"` for a student with no marks in the same change: that alters the HTTP response, so it is recorded in `NOTES.md` as separate work.
- Leaving `patch.object` in the property test once the call passed the state: the patch no longer did anything.
- Removing the now unused `loaded` fixture from `tests/conftest.py` in this lab: it is outside the task and is noted in `NOTES.md` instead.

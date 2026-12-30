# Lab 03 - Task 2 Notes
## (a) GET /students/NOPE

Command:
curl.exe -i localhost:8000/students/NOPE

Result:
HTTP 200 OK
{"error": "not found"}

Server error:
None
## (b) POST /students with body 5

Command:
curl.exe -i -X POST localhost:8000/students -d "@requests/bad-student.json"

Result:
No reply from server.
curl: (52) Empty reply from server

Server error:
TypeError: argument of type 'int' is not a container or iterable
Traceback points to gradebook.py line 89 in do_POST.
## (c) Invalid mark score "abc"

Commands:
curl.exe -i -X POST localhost:8000/students -d "@requests/student.json"
curl.exe -i -X POST localhost:8000/assessments -d "@requests/assessment.json"
curl.exe -i -X POST localhost:8000/marks -d "@requests/bad-mark.json"
curl.exe -i localhost:8000/students/S1

Result:
Assessment creation: HTTP 200 OK
Bad mark submission: HTTP 200 OK
{"ok": true}

GET /students/S1:
No reply from server.
curl: (52) Empty reply from server

Server error:
ValueError: could not convert string to float: 'abc'
The error occurred in gradebook.py line 39 inside pct(),
called from do_GET() at line 65.
## (d) Assessment with total "0"

Commands:
curl.exe -i -X POST localhost:8000/students -d "@requests/student.json"
curl.exe -i -X POST localhost:8000/assessments -d "@requests/zero-assessment.json"
curl.exe -i -X POST localhost:8000/marks -d "@requests/mark.json"
curl.exe -i localhost:8000/report

Result:
Student creation: HTTP 200 OK
Assessment with total "0": HTTP 200 OK
Mark submission: HTTP 200 OK
{"ok": true}

GET /report:
No reply from server.
curl: (52) Empty reply from server

Server error:
ZeroDivisionError: division by zero
The error occurred in gradebook.py line 38 inside pct(),
called from do_GET() at line 73.
## (e) Mark for an assessment that does not exist

Commands:
curl.exe -i -X POST localhost:8000/students -d "@requests/student.json"
curl.exe -i -X POST localhost:8000/marks -d "@requests/missing-assessment-mark.json"

Result:
Student creation: HTTP 200 OK

Mark submission:
HTTP 200 OK
{"ok": true}

The service incorrectly accepted a mark for an assessment that does not exist.

Server error:
None
## Why gradebook.json was deleted

gradebook.json was deleted between tests to reset the service to a clean state.
Otherwise, students, assessments and marks created by earlier tests would remain
and could affect the results of later tests.

## Ruff check

Command:
ruff check .

Bare except statements found:
- gradebook.py line 18
- gradebook.py line 27
- gradebook.py line 83

# Lab 04 - Task 8 Notes

## Proving the tests can fail

With the `/` in `pct()` changed to `*` for a moment, `python -m pytest` ended with:

    3 failed, 25 passed in 0.15s

The three failing tests were the pct() cases A1-15, A1-20 and A1-15-and-A2-40,
which is exactly where the division matters. After undoing the change every
test passed again.

## Which test uses which double

- Stub: `frozen_clock` in tests/test_add_mark.py, a clock that always returns
  "2026-10-12 09:00:00", so the stored time can be checked exactly.
- Fake: the `state` fixture from tests/conftest.py, a plain dict that stands in
  for the real gradebook in tests/test_add_mark.py; and the real file inside
  tmp_path in tests/test_storage.py.
- Mock: `Mock()` in place of `save` in tests/test_add_mark.py; the tests check
  that it was called exactly once for a good mark and never for a bad one.

## Why pct() and the file were not mocked

- pct() is plain logic with no call that leaves the program, so the test simply
  gives it a small gradebook and checks the string it returns. Mocking it would
  only test the mock.
- In Task 5 tmp_path gives a real, empty folder for each test, so load() and
  save() are tested against a real file. That proves the real file handling
  works; a mocked file would not.

# Lab 05 Notes

## Task 1 - first coverage run

- Total coverage: 51% (branch coverage on, tests/ and .venv/ omitted).
- File with the lowest coverage: gradebook.py (36%).

## Task 2 - ensure_weight_fits built with TDD

- Cycle 1 ([], 50) failed first with: `ERROR tests/test_rules.py - ModuleNotFoundError: No module named 'rules'` (the right reason: the module did not exist yet)
- Cycle 2 ([60], 50) failed first with: `FAILED tests/test_rules.py::test_sixty_plus_fifty_is_rejected_and_the_message_names_the_limit - Failed: DID NOT RAISE ValidationError`
- Cycle 3 ([60], 40): the test passed at once (3 passed, it never went red); the sum check from cycle 2 already allows exactly 100, so this cycle only pins the rule down.
- Cycle 4 ([9.3, 27.3, 33.7], 29.7) failed first with: `FAILED tests/test_rules.py::test_weights_that_add_up_to_100_on_paper_fit - errors.ValidationError: weight: total would be 100.00000000000001, which is more than 100` - Python adds the floats to 100.00000000000001, so a tolerance of 1e-9 was added.

## Task 5 - coverage is not quality

- Total coverage after Task 4: 55%.
- The weak test alone covered 23% of gradebook.py, including almost every line of pct(), although it asserts nothing.
- With the `/` in pct() changed to `*`, the weak test still passed (1 passed in 0.46s) while the whole suite failed (3 failed, 33 passed in 0.61s).
- What coverage told me: which lines of gradebook.py ran during the tests, and that main() and the HTTP handler methods run under no test at all.
- What it could not tell me: whether any test checked the result; a test with no assert gives the same green lines as a real test, so a wrong pct() went unnoticed.
- A function in gradebook.py with no test at all: main().

## Task 6 - boundary tests

- With `>` changed to `>=` in the score check of add_mark, pytest ended with `1 failed, 44 passed in 0.57s`. The boundary test that caught it:
  - `FAILED tests/test_boundaries.py::test_score_on_the_edge_of_a_total_of_20_is_accepted[score-20] - errors.ValidationError: score: cannot be above total`
- The change was undone with git restore; all tests pass again.

## Task 7 - hypothesis finds a defect in pct()

- The property "the percentage of a student with one assessment of weight 10 never exceeds 10" failed. Shrunk counterexample:

```
Failing test case: test_percentage_never_exceeds_the_weight_of_the_only_assessment(
scores=[1, 20],
)
```

- The defect: every mark is counted, so two marks for the same student and assessment both add to the total. pct() adds score * weight / total for each mark without dividing by the weight sum, so a second mark pushes the percentage above the assessment's weight. The rule is that a new mark must replace the old one; the test is marked xfail(strict=True) until Task 8 fixes it.

## Task 8 - defect fixed, final checks

- The new add_mark test (scores 5 then 18 leave exactly one mark with score 18) failed first with two marks stored, then passed once add_mark removes the old mark before appending.
- The xfail marker was removed from the property test and it passes.
- Final coverage: 56%. pytest, ruff check ., mypy gradebook.py and mypy --strict errors.py models.py rules.py are all clean.

# Lab 06 Notes - bug hunt

| Bug | Cause | Fix | Test |
|-----|-------|-----|------|
| A - `/students/S1/` says not found | First bad commit (git bisect): `081e769` "Add centralized error handling to gradebook service". It began to take the id with `self.path.removeprefix("/students/")`, so the id became `S1/` or `S1?format=json` and no student has that id. | In `_get` the id is now `self.path.partition("?")[0].removeprefix("/students/").removesuffix("/")`: the query string and one trailing slash are ignored. | `tests/test_http.py::test_student_is_found_with_a_trailing_slash_or_a_query_string` (plain, trailing-slash, query-string) |
| B - assessment "already exists" after a failed save | Seen at the breakpoint just before `save()`: `p assessment.id` gave `'A3'` and `p list(state["assessments"])` gave `['A1', 'A2', 'A3']`. `add_assessment` stores the assessment in memory first and saves afterwards, so when `save()` raises `OSError` the assessment stays in `state` although it is not in the file, and the retry is a conflict. | `save()` is now inside `try`; on `OSError` the new assessment is deleted from `state["assessments"]`, `logger.warning("could not save assessment %s; change rolled back", ...)` is written and the same error is raised again. | `tests/test_add_assessment.py::test_failed_save_leaves_no_trace` |
| C - a wrong file gives 500 instead of 400 | Last line of the traceback: `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x80 in position 0: invalid start byte`, raised by `json.loads(body)` in `_read_payload`. Bytes that are not UTF-8 fail before any JSON is parsed, so an `except` that only names `json.JSONDecodeError` lets the error reach the 500 handler. | `_read_payload` now catches `ValueError`, the parent of both `json.JSONDecodeError` and `UnicodeDecodeError`, and raises `ValidationError("body: invalid JSON")`, which is a 400. | `tests/test_http.py::test_body_that_is_not_utf8_is_a_bad_request` |

Notes on the three bugs:

- Bug A: `git bisect good HEAD~6` could not be used, because `python check_trailing_slash.py` also exits with 1 at `HEAD~6`: in my project the line was already `removeprefix` since Lab 3, so the six Task 2 commits did not break it. I checked older commits by hand, found that `c3d6c87` (start of Lab 3) exits with 0, and bisected between `c3d6c87` (good) and `bug-hunt` (bad). Git tested 5 of the 37 commits in between and named `081e769`.
- The helper script is kept in `tools/check_trailing_slash.py`. After the move ruff reported its imports as unsorted (I001), so they are now one per line, and the script adds the project folder to `sys.path` so that `python tools/check_trailing_slash.py` still finds `gradebook`.
- Final checks on `bug-hunt`: 52 tests pass; `ruff check .`, `mypy gradebook.py` and `mypy --strict errors.py models.py rules.py` report nothing.
- Bug C: my service already answered 400 for `bad.bin`, because the Lab 3 `_read_payload` named `UnicodeDecodeError` next to `json.JSONDecodeError`. To see the bug and to prove that the new test can fail, I removed `UnicodeDecodeError` from the `except` for a moment: curl then gave 500, the server window showed the traceback above and the test failed with `assert 500 == 400`. The final code catches `ValueError`.

# Lab 08 Notes - legacy seams

Lab 07 (`report.py`) is outside today's task: this lab only touches `pct()` in `gradebook.py` and its tests.

## Task 2 - observed response of GET /report

With S2 (Bilal) inserted before S1 (Ayesha), assessment A1 (weight 10, total 20) and one S2 mark of 15, the service answers status 200 with:

```
[{"id": "S2", "name": "Bilal", "pct": "7.5"}, {"id": "S1", "name": "Ayesha", "pct": "0"}]
```

The rows are in insertion order (S2 before S1, not sorted by id), `pct` is a string, and a student with no marks gets `"0"`.

## Task 3 - who calls pct()

`rg -n "pct\(" gradebook.py tests` gives:

```
gradebook.py:43:def pct(sid: str) -> str:
gradebook.py:217:            student["percentage"] = pct(sid)
gradebook.py:232:                        "pct": pct(sid),
tests\test_pct.py:1:"""Tests for pct(), the percentage calculation."""
tests\test_pct.py:28:    result = gradebook.pct("S1")
tests\test_pct.py:40:    result = gradebook.pct("S1")
tests\test_properties.py:30:        assert float(gradebook.pct("S1")) <= 10
```

Line 43 is the definition and tests\test_pct.py:1 is only a docstring; the other five lines are callers.

| Caller | Hidden dependency | Change needed |
|--------|-------------------|---------------|
| `gradebook.py:217` - `Handler._get`, route `GET /students/<id>` | `pct(sid)` reads the module-level `STATE` | call `pct(STATE, sid)` |
| `gradebook.py:232` - `Handler._get`, route `GET /report` | `pct(sid)` reads the module-level `STATE` once per student | call `pct(STATE, sid)` |
| `tests/test_pct.py:28` - `test_pct_is_the_weighted_percentage_of_the_marks` | needs the `loaded` fixture, which monkeypatches `gradebook.STATE` | use the plain `state` fixture and call `pct(state, "S1")` |
| `tests/test_pct.py:40` - `test_mark_for_an_assessment_that_does_not_exist_is_ignored` | needs the `loaded` fixture, which monkeypatches `gradebook.STATE` | use the plain `state` fixture and call `pct(state, "S1")` |
| `tests/test_properties.py:30` - `test_percentage_never_exceeds_the_weight_of_the_only_assessment` | wraps the call in `patch.object(gradebook, "STATE", state)` | call `pct(state, "S1")` and remove `patch.object` |

The HTTP tests in `tests/test_http.py` reach `pct()` only through the two routes, so they need no change.

## Task 4 - the seam: pct(state, sid)

- Red first: the new test `test_pct_reads_marks_from_the_state_it_is_given` failed with `TypeError: pct() takes 1 positional argument but 2 were given`.
- `pct` is now `pct(state: dict[str, Any], sid: str) -> str` and reads `state["marks"]` and `state["assessments"]`. The formula was not touched.
- With only `gradebook.py` changed, 7 tests failed with `TypeError: pct() missing 1 required positional argument: 'sid'` (the 6 old cases in `tests/test_pct.py` and the property test), while the HTTP tests passed. That is every caller that had not been updated yet, and no others.

Callers changed:

| Caller | Before | After |
|--------|--------|-------|
| `gradebook.py`, route `GET /students/<id>` | `pct(sid)` | `pct(STATE, sid)` |
| `gradebook.py`, route `GET /report` | `pct(sid)` | `pct(STATE, sid)` |
| `tests/test_pct.py`, both existing tests | `loaded` fixture, `gradebook.pct("S1")` | `state` fixture, `gradebook.pct(state, "S1")` |
| `tests/test_properties.py` | `with patch.object(gradebook, "STATE", state): gradebook.pct("S1")` | `gradebook.pct(state, "S1")`, no patch |

The expected values in `tests/test_pct.py` are unchanged ("0", "7.5", "10.0", "0.0", "31.5").

## Task 5 - isolation and final checks

- `test_two_states_with_the_same_student_id_give_independent_results` builds two separate gradebooks, both with student S1: a mark of 15 gives "7.5" and a mark of 20 gives "10.0". Asking again gives the same answers, and both dictionaries are unchanged afterwards. The test never touches `gradebook.STATE`.
- Observed response after the change: `GET /report` still answers 200 with `[{"id": "S2", "name": "Bilal", "pct": "7.5"}, {"id": "S1", "name": "Ayesha", "pct": "0"}]`; the characterisation test from Task 2 passes unchanged.
- Final checks: `pytest -q` 55 passed; `ruff check .` and `mypy gradebook.py` report nothing.

Behaviour I would address separately (not changed today):

- A student with no marks gets the string `"0"`, but a student whose only mark is a score of 0 gets `"0.0"`. The two zeros look different to a client. Changing that is a change to the HTTP response, so it needs its own decision, its own test and its own commit.
- The `loaded` fixture in `tests/conftest.py` has no user any more now that `pct()` takes its state; it can be removed in a separate clean-up.

# Lab 07 Notes - code smells in report.py

This lab was done after Lab 08. It only adds `report.py` and `tests/test_report.py`; `gradebook.py` is not touched.

Smells found by reading `build_report` (line numbers are those of the handout version):

| Smell | Where | Refactoring |
|-------|-------|-------------|
| Unclear name | `r`, `t`, `g`, `m`, `ag` (lines 7-18 and 23-30): one letter each, so the reader must guess what they hold. `sum_all`, `avg` and `text` are vague too. | Rename Variable: `student`, `score`, `grade`, `mark`, `average_grade`, `total_score`, `average`, `report` |
| Long function | `build_report` (lines 4-32) does four jobs: adds up a student's marks, turns a score into a letter, formats the lines and works out the class average. | Extract Function: `weighted_score(marks)` and `letter_grade(score)` |
| Duplicate code | The `if / elif / elif / else` chain on lines 11-18 appears again on lines 23-30, with only the variable names changed. | Extract Function `letter_grade(score)`, then call it twice |
| Magic number | `85`, `70` and `50` on lines 11, 13, 15 and again on 23, 25, 27: six bare numbers for three grade limits. | Named Constant: `GRADE_A = 85`, `GRADE_B = 70`, `GRADE_C = 50` |
| Repeated string joining | Lines 19 and 31 build the output with `+` and `str(...)`, which hides the shape of the line. | Replace the joining with f-strings |

Result after the refactoring:

- `build_report` went from 29 lines with four jobs to 13 lines that read like the report itself; `weighted_score` and `letter_grade` each do one job.
- The grade limits are written once, as `GRADE_A = 85`, `GRADE_B = 70` and `GRADE_C = 50`, instead of six bare numbers.
- `pytest` gave 59 passed after every step. `tests/test_report.py` was never changed: `git log --oneline -- tests/test_report.py` shows one commit.
- `ruff check .` and `mypy report.py` report nothing.

# Lab 9 Notes - SOLID in export.py

## Task 2 - the jobs of export_report

`export_report` in the handout version does four jobs, so it has four reasons to change:

1. It chooses the format from the name in `fmt` (the `if / elif / else` chain).
2. It builds the CSV text (header line, one line per row).
3. It builds the JSON text.
4. It writes the text to a file on disk.

A new format, a change to the CSV layout, a change to the JSON layout and a change to where the output goes would all mean editing this one function.

## Task 6 - which principle each task used

| Task | Principle | What changed |
|------|-----------|--------------|
| 2 | Single Responsibility | `to_csv` and `to_json` each build one format; `export_report` no longer knows how either text is made. |
| 3 | Open/Closed | The `if / elif` chain became the dictionary `FORMATTERS` and the function `render`, which looks the formatter up and raises `ValueError` for an unknown name. |
| 4 | Open/Closed, put to the test | The text format was added with one new function `to_text` and one new line in `FORMATTERS`. `git diff --stat export.py` showed 5 insertions and no deletions: no working code was edited. |
| 5 | Dependency Inversion | The file writing moved into `write_file`, and `export_report` receives its writer as the parameter `write`. Two tests pass a fake writer that appends to a list, so they need no files. |

Liskov Substitution and Interface Segregation were only discussed. Both show up in a small way: any function that takes the rows and returns a string can stand in for a formatter, and any function that takes a path and a text can stand in for the writer, so the fake writer in the tests behaves like `write_file` from the point of view of `export_report`. `export_report` depends only on those two small shapes and on nothing else.

### Why there is no abstract class Formatter

A formatter here has no data and one job: rows in, text out. A class `Formatter` with one subclass per format would be three classes with one method each, which is the "class with only one method and no data" sign from the handout: a function is enough. Python uses duck typing, so the dictionary already gives what the class hierarchy would give, and a new format is still one function and one line. If a format ever needs settings of its own, for example a CSV delimiter, that is the time to think about a class, not before.

### Final checks

- `pytest`: 65 passed. `ruff check .` and `mypy export.py tests` report nothing.
- The three tests from the handout were not changed: since the commit that added `tests/test_export.py` the file has 34 insertions and no deletions.

# Lab 10 notes

## Task 4 - the commit that broke can_sit_exam

The rule is that 75 percent attendance is enough, but on the branch `history` `can_sit_exam(75)` returned `False`.

`git bisect` was given the newest commit as bad and `HEAD~6` (Add can_sit_exam) as good, and `git bisect run` tested three commits by itself.

- First bad commit: `c28c7d4` (`c28c7d4220808d566956e3eef3fba08313f5f126`), message "Tidy can_sit_exam".
- What it changed: one line, `return percent >= MINIMUM` became `return percent > MINIMUM`, so exactly 75 was no longer enough.
- Fix: put `>=` back. `tests/test_attendance.py` now checks that 75 can sit the exam and 74.9 cannot.

## Task 3 - the graph before and after the rebase

Before, `bonus` and `main` had each one commit that the other did not have, so the graph forked after the merge of `docs`:

```
* 69f3192 Start the Lab 10 notes
| * 5d824f1 Add add_bonus, capped at 100, with a test
|/
*   8c0716f Merge branch 'docs'
```

After `git rebase main` on `bonus` and `git merge bonus` on `main`, the history is one straight line and the merge was a fast-forward, with no merge commit:

```
* a184f95 Add add_bonus, capped at 100, with a test
* 69f3192 Start the Lab 10 notes
*   8c0716f Merge branch 'docs'
```

The commit "Add add_bonus" has the same message and the same change, but a new hash (`5d824f1` became `a184f95`): the rebase made it again on top of the newest `main`.

## Task 6 - answers

**(a) How is merge different from rebase?**
Both bring the work of two branches together. A merge leaves every commit as it is and, when both branches have moved, adds one merge commit with two parents, so the graph shows that the work happened side by side (Task 2, "Merge branch 'docs'"). A rebase takes my commits off and makes them again on top of the other branch, so the history becomes one straight line with no merge commit, but my commits get new hashes (Task 3).

**(b) Why must you not rebase pushed commits?**
A rebase does not move commits, it makes new copies with new hashes and drops the old ones from my branch. If the old ones were already pushed, other people may have them and may have built on them. Their history and mine then no longer agree: I would have to force the push, and they would get the same changes twice or conflicts when they pull. Commits that only exist on my machine can be rebased safely because nobody else has them. That is why `bonus` was rebased before anything was pushed.

**(c) Why did the given test of ranking.py pass although the code had problems?**
The test only tried the normal case: a class of two students with marks above 0, and one call of `honour_list`. Every problem was in a case it never tried: a highest mark of 0, an empty class, and a second call. A passing test says that the tested cases work, nothing more. The problems were found by reading the code against the three rules and asking what happens for a zero, an empty input and a repeated call; ruff found only one of them (the shared default list).

### Final checks

- `pytest`: 76 passed. `ruff check .` and `mypy result.py attendance.py ranking.py tests` report nothing.
- `make_history.py` was deleted and never committed.

# Lab 11 notes

## Task 1 - what is installed today

- Python version (`python --version`): Python 3.14.0
- pytest version (`python -m pip list`): pytest 9.1.1

Why could a classmate who installs pytest next month get a different version? `python -m pip install pytest` names no version, so pip takes the newest release on the day it runs. My 9.1.1 was the newest when this environment was made; a fresh install today already gives pytest 9.2.0, and next month it may be newer again. The same command gives a different environment on a different day.

## Task 3 - what the lockfile holds

`python lock.py` wrote 18 pinned packages to `requirements.txt`.

Packages I asked for in `dev` (pyproject.toml): `pytest`, `ruff`, `mypy` and `build`. I added two more that my own tests need, `hypothesis` (tests/test_properties.py) and `coverage` (Lab 5).

Packages in the file that I did not ask for, for example:

- `pluggy` and `iniconfig`: pytest needs them.
- `mypy_extensions` and `typing_extensions`: mypy needs them.
- `sortedcontainers`: hypothesis needs it.
- `pyproject_hooks`: build needs it.

They are pinned too, so a new release of one of them cannot change my environment without a visible change in this file.

## Task 4 - rebuild and drift

`.venv` was deleted and made again, and `python -m pip install -r requirements.txt` installed the same 18 packages. After `python lock.py`, `git diff requirements.txt` printed nothing: the rebuilt environment is the same as the one that was locked.

Then drift was caused on purpose with `python -m pip install pytest==8.0.0`. After `python lock.py`, `git diff requirements.txt` showed exactly which package had changed:

```
-pytest==9.1.1
+pytest==8.0.0
```

Undo: `git checkout requirements.txt`, `python -m pip install -r requirements.txt`, `python lock.py`. `git diff requirements.txt` printed nothing again.

## Task 5 - what is inside the wheel

`python -m build` made two files in `dist`: `gradebook_service-0.1.0.tar.gz` (the source) and `gradebook_service-0.1.0-py3-none-any.whl` (the wheel).

Inside the wheel:

- the nine modules listed in `py-modules`: `attendance.py`, `errors.py`, `export.py`, `gradebook.py`, `models.py`, `ranking.py`, `report.py`, `result.py`, `rules.py`;
- the folder `gradebook_service-0.1.0.dist-info` with `METADATA`, `WHEEL`, `top_level.txt` and `RECORD`.

Not inside the wheel: the `tests` folder, `lock.py`, `requirements.txt`, `pyproject.toml`, `pytest.ini`, `README.md`, `NOTES.md`, `AI-USAGE.md`, `REVIEW.md`, the `requests` and `tools` folders, and everything that Git ignores (`.venv`, `dist`). A wheel holds only what is needed to use the project, not what is needed to develop it.

Proof that the wheel is complete: it was installed in a new environment `..\wheel-test`, outside the project folder, and `import result; print(result.letter(70))` printed `B` there. `result.__file__` pointed into `wheel-test\Lib\site-packages`, so the installed copy was used, not the file in my project.

## A problem on the way

After `requires-python = ">=3.11"` was added to `pyproject.toml`, `ruff check .` reported one error that it had never reported before: `UP017 Use datetime.UTC alias` in `gradebook.py`. ruff reads the Python version from `pyproject.toml`, and `datetime.UTC` exists from Python 3.11. The line was changed to `datetime.UTC` in its own commit; the tests stayed green.

## Task 6 - answers

**(a) Range or pin, when do you use each?**
A range (`pytest>=8`) goes in `pyproject.toml`: it says what the project accepts, and leaves room for newer versions. A pin (`pytest==9.1.1`) goes in `requirements.txt`: it says what was really installed, for every package, so that everybody gets the same environment. I ask with ranges and I rebuild with pins.

**(b) Why is requirements.txt committed but .venv is not?**
`requirements.txt` is a small text file that describes the environment; it can be reviewed, and `git diff` shows exactly which package changed. `.venv` is the environment itself: thousands of files that only fit one computer and one Python. It can be built again from `requirements.txt` at any time, as Task 4 showed, so there is nothing to gain by storing it.

**(c) Why test the setup steps on a fresh copy?**
My own folder has things that are not in Git: the old `.venv`, the `dist` folder, packages installed by hand. Steps that work there can still fail for a new person. A fresh clone has only what was committed, so it is the same test a classmate or a server would run. If `pytest` passes there by following only the README, the build is reproducible.

# Lab 12 notes

## Task 1 - the first run

- Workflow: `CI`. Name of the run: "Add the first CI workflow: run the tests on every push" (run #1, branch `ci`). GitHub names a run after the message of the commit that started it.
- Result: green. It took 28 seconds in total; the job `checks` itself ran for 19 seconds, of which 8 seconds were `python -m pip install -r requirements.txt` and 4 seconds `python -m pytest`.

## Task 2 - quality gates

- Two steps were added after the tests: `ruff check .` and `mypy` on the handout's modules plus my own (`gradebook.py`, `report.py`, `models.py`, `rules.py`, `errors.py`) and `tests`. Both passed on my laptop first. Run #2 "Add the quality gates ruff and mypy to the workflow" is green (22 seconds).

## Task 3 - a red build

- Branch `bad`, run #3 "Add an unused import to result.py": red.
- The step that failed is `ruff check .`. The error lines:

  ```
  F401 [*] `os` imported but unused
   --> result.py:1:8
  Found 1 error.
  Error: Process completed with exit code 1.
  ```

- The earlier steps all passed: checkout, setup-python, `python -m pip install -r requirements.txt`, `python -m pip install -e . --no-deps` and `python -m pytest` (76 passed). An unused import does not change what the code does, so the tests cannot see it.
- The job is red anyway because every step is a gate: the steps run in order and the job stops at the first one that fails. `ruff check .` ended with exit code 1, so the job failed and the `mypy` step after it was skipped.
- Fix: the line `import os` was removed. Run #4 "Remove the unused import again" on `bad` is green (23 seconds).

## Task 4 - matrix

- The job has a `strategy` block with `python-version: ["3.11", "3.12", "3.13"]`, and `setup-python` uses `${{ matrix.python-version }}`. Run #5 "Run the checks on Python 3.11, 3.12 and 3.13 with a matrix" shows three jobs, `checks (3.11)`, `checks (3.12)` and `checks (3.13)`, all green (42 seconds in total; the jobs run at the same time).

## Task 5 - cache and badge

- `cache: pip` was added under `with:` of `setup-python`, and the CI badge was added to `README.md`.
- Time of the step `python -m pip install -r requirements.txt`:

  | Run | 3.11 | 3.12 | 3.13 |
  | --- | --- | --- | --- |
  | First run, #6 (log: "pip cache is not found") | 5 s | 7 s | 8 s |
  | Second run, #7 "Run CI again" (log: "Cache restored successfully") | 6 s | 4 s | 6 s |

- In the first run pip downloaded all 36 files. In the second run the log shows no download at all: every package came from the restored cache (about 34 MB). The step is only a little faster, because these packages are small and the runner downloads quickly; the cache saves the download, not the installing. With bigger dependencies the difference would be larger.

## Task 6 - protect main

- Pull request #1 "Add continuous integration with GitHub Actions" was opened from `ci` to `main`. The rule for `main`: a pull request is required, the checks `checks (3.11)`, `checks (3.12)` and `checks (3.13)` must pass, and the rule also applies to administrators.
- A mistake, and what it taught me: to test the rule I ran `git push origin ci:main`, and I expected it to be refused. It was accepted. These exact commits were already in pull request #1 and all the required checks on them were green, so GitHub took the push and marked #1 as merged. The rule does not block commits that have already passed the gate in an open pull request. So #1 was merged a little earlier than planned, and these last notes go to `main` through a second pull request (#3).
- Branch `red` with the unused import, pull request #2 "Add the unused import again": the checks are red and the pull request is blocked. GitHub answered a merge attempt with "3 of 3 required status checks have not succeeded: 1 failing." and `git push origin red:main` was refused with "GH006: Protected branch update failed". #2 was closed without merging.

### (a) What is a quality gate?

A check that must pass before code may go further: here the tests, `ruff check .` and `mypy`. Each one is a step of the CI job, and a step that fails makes the job red, which means "do not merge". The gate is automatic and the same for everyone, so it does not depend on somebody remembering to run the tools.

### (b) What can a matrix find that one Python version cannot?

Problems that exist only on another version. One version shows only that the code works there. With 3.11, 3.12 and 3.13 the matrix would find a feature that is too new for 3.11 (in Lab 11 `datetime.UTC` came with `requires-python = ">=3.11"`; on 3.10 it would fail), something that was removed or changed in a newer version, and a pinned package that has no release for one of the versions, so that the install step itself fails there.

### (c) Why protect main?

`main` is the branch that everybody builds on and that is handed in, so it must always work. Without the rule one direct push of untested code breaks it for all. With the rule every change comes through a pull request and the Merge button stays disabled until the checks are green, also for the owner. The red pull request #2 showed it: its unused import never reached `main`.

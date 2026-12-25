# Review of ranking.py

Reviewed on the branch `review`, before any change to the code. The given test passes, so every comment below is about a case that the test does not try. Each problem was confirmed by calling the function, not only by reading.

The rules:

1. `top_student` returns the name with the highest percentage, even if that percentage is 0.
2. For an empty class, `top_student` and `class_average` raise `ValueError`.
3. `honour_list` called without a list starts a new list every time.

## Comments

### 1. top_student, lines 3 to 6: a highest percentage of 0 is never found

- Problem: `highest` starts at `0.0` and the test is `percentage > highest`. A student with 0 is never greater than 0, so `top_student({"Ayesha": 0.0})` returns `""`.
- Why it matters: rule 1 says the top student is returned even with 0. The caller gets an empty name and no error, so the mistake is easy to miss.
- Change: start `highest` below every possible percentage (`float("-inf")`), so the first student always becomes the best so far.

### 2. top_student, line 9: an empty class returns "" instead of raising

- Problem: with no students the loop does not run and the function returns `""`.
- Why it matters: rule 2 asks for `ValueError`. An empty string looks like a name to the code that calls it.
- Change: check `if not marks:` first and raise `ValueError`.

### 3. class_average, line 17: an empty class raises ZeroDivisionError

- Problem: `total / len(marks)` divides by zero for an empty class.
- Why it matters: rule 2 asks for `ValueError`. A caller that catches `ValueError`, as the rule tells it to, would not catch this.
- Change: check `if not marks:` first and raise `ValueError`.

### 4. honour_list, line 20: the default list is shared between calls

- Problem: `names: list[str] = []` is created once, when the function is defined. `honour_list("Ayesha")` followed by `honour_list("Bilal")` returns `["Ayesha", "Bilal"]`: the second call does not behave like the first.
- Why it matters: rule 3 says every call without a list starts a new list. Names from one call leak into the next.
- Change: use `names: list[str] | None = None` and start a new list inside the function when it is `None`.

### 5. Smaller points (no rule broken)

- `top_student`: with a tie, the student who comes first in the dictionary wins. The rules do not say what should happen, and the docstring does not mention it. The docstring should say it.
- `honour_list`: the docstring says "Add a name to the list and return it" but does not say that a list passed in by the caller is changed in place.
- Which rule has no test: none of the three rules has one. The only test uses a normal class of two students and calls `honour_list` once.

## What ruff found

`ruff check .` reported one error: `B006 Do not use mutable data structures for argument defaults` at `ranking.py:20`. That is comment 4. It did not report comments 1, 2 or 3: they are mistakes in what the code does for a zero or an empty class, and a linter does not know the rules of the gradebook. `mypy` reported nothing.

## Fixes

Each problem got a test that failed first, then the fix, in its own commit:

| Comment | Test | Commit message |
|---------|------|----------------|
| 1 | `test_top_student_with_zero_percent` | Return the top student even when the highest percentage is 0 |
| 2 and 3 | `test_empty_class_is_rejected` | Raise ValueError for an empty class |
| 4 | `test_honour_list_starts_a_new_list_every_time` | Start a new honour list on every call |

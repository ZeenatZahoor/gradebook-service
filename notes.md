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
# gradebook-service

![CI](https://github.com/ZeenatZahoor/gradebook-service/actions/workflows/ci.yml/badge.svg)

The department's gradebook. Records students, assessments and marks; reports percentages.

## Setup

Run these five commands in the project folder (Windows PowerShell, Python 3.11 or newer):

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
python -m pytest
```

On Linux and macOS the second command is `source .venv/bin/activate`. If PowerShell blocks the activate script, use `.venv\Scripts\python` in place of `python` in the last three commands.

`requirements.txt` holds the exact version of every package. After a package is added or updated, run `python lock.py` to write it again and commit the change.

## Run

```bash
python3 gradebook.py          # http://localhost:8000
```

```bash
curl -X POST localhost:8000/students     -d '{"id":"S1","name":"Ayesha"}'
curl -X POST localhost:8000/assessments  -d '{"id":"A1","title":"Quiz 1","weight":"10","total":"20"}'
curl -X POST localhost:8000/marks        -d '{"student":"S1","assessment":"A1","score":"15"}'
curl localhost:8000/students/S1
curl localhost:8000/report
```

It works. That is the only claim made for it.

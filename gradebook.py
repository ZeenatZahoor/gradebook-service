# gradebook.py -- the department gradebook service
# started by someone who left. it works. don't touch it.

import datetime
import http.server
import json
import logging
import sys

from errors import ConflictError, NotFoundError, ValidationError
from models import parse_assessment, parse_mark, parse_student

DATA = "gradebook.json"
STATE = {}


def load():
    global STATE

    try:
        with open(DATA, encoding="utf-8") as f:
            STATE = json.load(f)
    except FileNotFoundError:
        STATE = {"students": {}, "assessments": {}, "marks": []}


def save():
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(STATE, f)


def pct(sid):
    total = 0
    got = 0

    for mark in STATE["marks"]:
        if mark["student"] == sid:
            assessment = STATE["assessments"].get(mark["assessment"])

            if assessment:
                got = (
                    got
                    + float(mark["score"])
                    * float(assessment["weight"])
                    / float(assessment["total"])
                )
                total = total + float(assessment["weight"])

    if total == 0:
        return "0"

    return str(round(got, 2))


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle(self, action):
        try:
            status, body = action()
        except ValidationError as exc:
            self._send(400, {"error": str(exc)})
        except NotFoundError as exc:
            self._send(404, {"error": str(exc)})
        except ConflictError as exc:
            self._send(409, {"error": str(exc)})
        except Exception:
            logging.exception("unexpected error while handling request")
            self._send(500, {"error": "internal error"})
        else:
            self._send(status, body)

    def _read_payload(self):
        raw_length = self.headers.get("Content-Length", "0")

        try:
            length = int(raw_length)
        except ValueError:
            raise ValidationError("Content-Length: must be a number") from None

        if length < 0:
            raise ValidationError("Content-Length: must not be negative")

        raw = self.rfile.read(length)

        try:
            return json.loads(raw)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ValidationError("body: invalid JSON") from None

    def _get(self):
        if self.path == "/students":
            return 200, list(STATE["students"].values())

        if self.path.startswith("/students/"):
            sid = self.path.removeprefix("/students/")

            if not sid or "/" in sid:
                raise NotFoundError("unknown route")

            if sid not in STATE["students"]:
                raise NotFoundError("student not found")

            student = dict(STATE["students"][sid])
            student["percentage"] = pct(sid)

            return 200, student

        if self.path == "/assessments":
            return 200, list(STATE["assessments"].values())

        if self.path == "/report":
            report = []

            for sid in STATE["students"]:
                report.append(
                    {
                        "id": sid,
                        "name": STATE["students"][sid]["name"],
                        "pct": pct(sid),
                    }
                )

            return 200, report

        raise NotFoundError("unknown route")

    def _post(self):
        if self.path not in {"/students", "/assessments", "/marks"}:
            raise NotFoundError("unknown route")

        payload = self._read_payload()

        if self.path == "/students":
            student = parse_student(payload)

            if student.id in STATE["students"]:
                raise ConflictError("student id already exists")

            record = {
                "id": student.id,
                "name": student.name,
                "joined": str(datetime.datetime.now()),
            }

            STATE["students"][student.id] = record
            save()

            return 200, record

        if self.path == "/assessments":
            assessment = parse_assessment(payload)

            if assessment.id in STATE["assessments"]:
                raise ConflictError("assessment id already exists")

            # The parser validates the values first. Keeping the original
            # numeric representation preserves the old response format.
            record = {
                "id": assessment.id,
                "title": assessment.title,
                "weight": payload["weight"],
                "total": payload["total"],
            }

            STATE["assessments"][assessment.id] = record
            save()

            return 200, record

        mark = parse_mark(payload)

        if mark.student not in STATE["students"]:
            raise NotFoundError("student not found")

        if mark.assessment not in STATE["assessments"]:
            raise NotFoundError("assessment not found")

        assessment = STATE["assessments"][mark.assessment]

        if mark.score > float(assessment["total"]):
            raise ValidationError("score: cannot be above total")

        STATE["marks"].append(
            {
                "student": mark.student,
                "assessment": mark.assessment,
                "score": payload["score"],
                "at": str(datetime.datetime.now()),
            }
        )

        save()

        logging.info(
            "recorded mark for %s score %s",
            mark.student,
            mark.score,
        )

        return 200, {"ok": True}

    def do_GET(self):
        self._handle(self._get)

    def do_POST(self):
        self._handle(self._post)


def main(argv=sys.argv):
    logging.basicConfig(level=logging.INFO)

    load()

    port = 8000

    if len(argv) > 1:
        port = int(argv[1])

    logging.info("gradebook on %s", port)

    http.server.HTTPServer(("", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
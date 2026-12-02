# gradebook.py -- the department gradebook service
# started by someone who left. it works. don't touch it.

import datetime
import http.server
import json
import logging
import sys
from collections.abc import Callable
from typing import Any

from errors import ConflictError, NotFoundError, ValidationError
from models import Assessment, Mark, parse_assessment, parse_mark, parse_student
from rules import ensure_weight_fits

logger = logging.getLogger(__name__)

DATA = "gradebook.json"
DEFAULT_PORT = 8000

STATE: dict[str, Any] = {}


def load() -> None:
    global STATE

    try:
        with open(DATA, encoding="utf-8") as f:
            STATE = json.load(f)
    except FileNotFoundError:
        STATE = {
            "students": {},
            "assessments": {},
            "marks": [],
        }


def save() -> None:
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(STATE, f)


def pct(state: dict[str, Any], sid: str) -> str:
    """Return the weighted percentage a student has earned so far, as a string.

    The gradebook is passed in, so the result depends only on the arguments.
    """
    total = 0.0
    earned = 0.0

    for mark in state["marks"]:
        if mark["student"] == sid:
            assessment = state["assessments"].get(mark["assessment"])

            if assessment:
                earned += (
                    float(mark["score"])
                    * float(assessment["weight"])
                    / float(assessment["total"])
                )
                total += float(assessment["weight"])

    if total == 0:
        return "0"

    return str(round(earned, 2))


def now() -> str:
    """Return the current UTC time as a string."""
    return str(datetime.datetime.now(datetime.timezone.utc))


def add_assessment(
    state: dict[str, Any],
    assessment: Assessment,
    save: Callable[[], None],
) -> None:
    """Check an assessment against the gradebook, then store it and save.

    All checks run before anything changes: a rejected assessment is not
    stored and save() is never called. If save() itself fails, the new
    assessment is removed again and the error is raised unchanged.
    """
    if assessment.id in state["assessments"]:
        raise ConflictError("assessment id already exists")

    existing_weights = [float(a["weight"]) for a in state["assessments"].values()]
    ensure_weight_fits(existing_weights, assessment.weight)

    state["assessments"][assessment.id] = {
        "id": assessment.id,
        "title": assessment.title,
        "weight": assessment.weight,
        "total": assessment.total,
    }

    try:
        save()
    except OSError:
        # The file was not written, so the gradebook in memory must not change either.
        del state["assessments"][assessment.id]
        logger.warning(
            "could not save assessment %s; change rolled back", assessment.id
        )
        raise


def add_mark(
    state: dict[str, Any],
    mark: Mark,
    now: Callable[[], str],
    save: Callable[[], None],
) -> None:
    """Check a mark against the gradebook, then store it and save.

    The clock and the save function are passed in, so a test can give
    its own: a stub clock, and a mock in place of the real file write.
    """
    # All checks come first, so a rejected mark leaves no trace.
    if mark.student not in state["students"]:
        raise NotFoundError("student not found")

    if mark.assessment not in state["assessments"]:
        raise NotFoundError("assessment not found")

    assessment = state["assessments"][mark.assessment]

    if mark.score > float(assessment["total"]):
        raise ValidationError("score: cannot be above total")

    # A student has one mark per assessment: a new mark replaces the old one.
    state["marks"][:] = [
        m
        for m in state["marks"]
        if not (m["student"] == mark.student and m["assessment"] == mark.assessment)
    ]

    state["marks"].append(
        {
            "student": mark.student,
            "assessment": mark.assessment,
            "score": mark.score,
            "at": now(),
        }
    )

    save()


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        logger.info(format, *args)

    def _send(self, code: int, obj: object) -> None:
        body = json.dumps(obj).encode()

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle(
        self,
        action: Callable[[], tuple[int, object]],
    ) -> None:
        try:
            status, body = action()
        except ValidationError as exc:
            self._send(400, {"error": str(exc)})
        except NotFoundError as exc:
            self._send(404, {"error": str(exc)})
        except ConflictError as exc:
            self._send(409, {"error": str(exc)})
        except Exception:
            logger.exception("unexpected error while handling request")
            self._send(500, {"error": "internal error"})
        else:
            self._send(status, body)

    def _read_payload(self) -> object:
        raw_length = self.headers.get("Content-Length", "0")

        try:
            length = int(raw_length)
        except ValueError:
            raise ValidationError(
                "Content-Length: must be a number"
            ) from None

        if length < 0:
            raise ValidationError(
                "Content-Length: must not be negative"
            )

        body = self.rfile.read(length)

        try:
            return json.loads(body)
        except ValueError:
            # json.JSONDecodeError and UnicodeDecodeError are both kinds of ValueError.
            raise ValidationError("body: invalid JSON") from None

    def _get(self) -> tuple[int, object]:
        if self.path == "/students":
            return 200, list(STATE["students"].values())

        if self.path.startswith("/students/"):
            # The id is the path without a query string or a trailing slash.
            sid = self.path.partition("?")[0].removeprefix("/students/").removesuffix("/")

            if not sid or "/" in sid:
                raise NotFoundError("unknown route")

            if sid not in STATE["students"]:
                raise NotFoundError("student not found")

            student = dict(STATE["students"][sid])
            student["percentage"] = pct(STATE, sid)

            return 200, student

        if self.path == "/assessments":
            return 200, list(STATE["assessments"].values())

        if self.path == "/report":
            report: list[dict[str, object]] = []

            for sid in STATE["students"]:
                report.append(
                    {
                        "id": sid,
                        "name": STATE["students"][sid]["name"],
                        "pct": pct(STATE, sid),
                    }
                )

            return 200, report

        raise NotFoundError("unknown route")

    def _post(self) -> tuple[int, object]:
        if self.path not in {
            "/students",
            "/assessments",
            "/marks",
        }:
            raise NotFoundError("unknown route")

        payload = self._read_payload()

        if self.path == "/students":
            student = parse_student(payload)

            if student.id in STATE["students"]:
                raise ConflictError(
                    "student id already exists"
                )

            student_record: dict[str, object] = {
                "id": student.id,
                "name": student.name,
                "joined": now(),
            }

            STATE["students"][student.id] = student_record
            save()

            return 200, student_record

        if self.path == "/assessments":
            assessment = parse_assessment(payload)

            add_assessment(STATE, assessment, save)

            return 200, STATE["assessments"][assessment.id]

        mark = parse_mark(payload)

        add_mark(STATE, mark, now, save)

        logger.info(
            "recorded mark for %s score %s",
            mark.student,
            mark.score,
        )

        return 200, {"ok": True}

    def do_GET(self) -> None:
        self._handle(self._get)

    def do_POST(self) -> None:
        self._handle(self._post)


def main(argv: list[str] | None = None) -> None:
    if argv is None:
        argv = sys.argv

    logging.basicConfig(level=logging.INFO)

    load()

    port = DEFAULT_PORT

    if len(argv) > 1:
        try:
            port = int(argv[1])
        except ValueError:
            raise SystemExit(
                f"port must be a whole number: {argv[1]!r}"
            ) from None

    if not 1 <= port <= 65535:
        raise SystemExit(
            "port must be a whole number from 1 to 65535"
        )

    logger.info("gradebook on %s", port)

    http.server.HTTPServer(
        ("", port),
        Handler,
    ).serve_forever()


if __name__ == "__main__":
    main()
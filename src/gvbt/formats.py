"""The ten versioned formats of gvbt, as `docs/formatos.md` states them."""

import contextlib
import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from gvbt import strictjson
from gvbt.errors import GvbtError
from gvbt.schema import (
    ANY_OBJECT,
    BOOLEAN,
    COMMAND,
    COUNT,
    ID,
    INTEGER,
    MOMENT,
    MONEY,
    PATH,
    TEXT,
    Choice,
    ListOf,
    Obj,
    fail,
    shown,
)
from gvbt.texts import SUPPORTED

VERSION = 1

TEXTS = ListOf(TEXT)
# A list of ids never repeats one.
IDS = ListOf(ID, non_empty=True, unique=True)
NAMED = ListOf(TEXT, non_empty=True, unique=True)
KIND = Choice(("mission", "charter", "canary"))
SURFACE = Choice(("web", "terminal", "desktop", "library", "docs"))
LEVEL = Choice(("low", "medium", "high"))
RESULT = Choice(("completed", "struggled", "failed"))
NAMES_BY_LANGUAGE = Obj({language: TEXT for language in SUPPORTED})
REFERENCE = Obj({"id": ID, "version": INTEGER})
TESTED_PRODUCT = Obj({"id": ID, "version": TEXT})
TIMES = Obj({"times": COUNT, "of": INTEGER})
MODEL = Obj({"name": TEXT}, {"effort": Choice(("low", "medium", "high", "xhigh", "max"))})
TRAITS = Obj({"experience": LEVEL, "patience": LEVEL, "viewport": Obj({"width": INTEGER, "height": INTEGER})})

# Each declaration leaves out `format` and `format_version`: `check` looks at them before anything else.
PRODUCT = Obj(
    {
        "id": ID,
        "name": TEXT,
        "repo": TEXT,
        "visibility": Choice(("public", "private")),
        "files": ListOf(PATH, non_empty=True),
        "surfaces": ListOf(Obj({"type": SURFACE, "entry": TEXT}, {"start": COMMAND}), non_empty=True),
        "external": ListOf(Obj({"service": TEXT, "substitute": TEXT})),
        "forbidden": TEXTS,
    },
    {"scenarios": ListOf(ID, unique=True)},
)
PROFILE = Obj(
    {
        "id": ID,
        "version": INTEGER,
        "name": NAMES_BY_LANGUAGE,
        "knowledge": Choice(("none", "public", "full")),
        "view": Choice(("window", "page")),
        "seeks": TEXT,
        "instructions": ListOf(TEXT, non_empty=True),
        "max_actions": INTEGER,
    },
    {
        "denied_actions": NAMED,
        "gives_up": Obj({"strategies": INTEGER, "idle_actions": INTEGER, "same_result": INTEGER}),
    },
)
SCENARIO = Obj(
    {
        "id": ID,
        "version": INTEGER,
        "name": NAMES_BY_LANGUAGE,
        "examines": TEXT,
        "rules": TEXTS,
        "oracles": ListOf(TEXT, non_empty=True),
        "measures": ListOf(Obj({"id": ID, "by": Choice(("agent", "script", "person")), "what": TEXT})),
    }
)
METHOD = Obj(
    {
        "version": INTEGER,
        "tester_rules": ListOf(TEXT, non_empty=True),
        "arbiter_rules": ListOf(TEXT, non_empty=True),
        "tools": ListOf(Obj({"surface": SURFACE, "actions": NAMED}), non_empty=True),
        "limits": Obj({"minutes": INTEGER, "usd": MONEY}),
        "models": Obj({"tester": MODEL, "arbiter": MODEL}),
    },
    {"based_on": INTEGER, "change": TEXT},
)
MISSION = Obj(
    {
        "id": ID,
        "version": INTEGER,
        "kind": KIND,
        "product": ID,
        "profile": ID,
        "surface": SURFACE,
        "goal": TEXT,
        "needs": TEXTS,
        "traits": ListOf(TRAITS, non_empty=True),
    },
    {"scenario": ID, "success": Obj({"what": TEXT}, {"command": COMMAND, "answer": TEXT})},
)
SESSION = Obj(
    {
        "id": ID,
        "round": ID,
        "product": TESTED_PRODUCT,
        "profile": REFERENCE,
        "mission": REFERENCE,
        "kind": KIND,
        "method": INTEGER,
        "repetition": INTEGER,
        "traits": TRAITS,
        "model": MODEL,
        "limits": Obj({"minutes": INTEGER, "actions": INTEGER, "usd": MONEY}),
        "room": TEXT,
        "started": MOMENT,
        "ended": MOMENT,
        "ended_by": Choice(("finished", "gave_up", "minutes", "actions", "usd", "blocked")),
        "state_check": Choice(("passed", "failed", "none")),
        "outcome": Choice(("completed", "struggled", "failed", "blocked")),
        "usage": Obj({"actions": COUNT, "input_tokens": COUNT, "output_tokens": COUNT, "usd": MONEY}),
    },
    {
        "scenario": REFERENCE,
        "claimed": RESULT,
        "blocked": Obj(
            {
                "by": Choice(("room", "driver", "gate", "agent", "usage_limit", "extra_tool", "person")),
                "detail": TEXT,
            }
        ),
        "recognized": TEXT,
        "invalid": Obj({"reason": Choice(("leak", "canary", "extra_tool")), "detail": TEXT}),
    },
)
TRACE_HEADER = Obj({"session": ID, "by": Choice(("tester", "arbiter")), "started": MOMENT})
TRACE_STEP = Obj(
    {"step": INTEGER, "at": MOMENT},
    {
        "expected": TEXT,
        "note": TEXT,
        "action": Obj({"tool": TEXT, "arguments": ANY_OBJECT}),
        "refused": TEXT,
        "result": TEXT,
        "console": TEXTS,
        "network": TEXTS,
        "screenshot": PATH,
    },
)
OBSERVATION = Obj(
    {
        "id": ID,
        "session": ID,
        "steps": ListOf(INTEGER, non_empty=True),
        "where": TEXT,
        "expected": TEXT,
        "happened": TEXT,
        "effect": Choice(("fine", "doubt", "detour", "stuck")),
    },
    {"looked_for": TEXT, "interpretation": TEXT},
)
CONFIRMED_STATES = ("confirmed", "sent", "accepted", "fixed", "verified", "reopened")
FINDING = Obj(
    {
        "id": ID,
        "product": TESTED_PRODUCT,
        "state": Choice(("observed", *CONFIRMED_STATES, "dismissed", "duplicate", "unreproduced")),
        "type": Choice(("defect", "friction", "docs", "idea")),
        "security": BOOLEAN,
        "title": TEXT,
        "where": TEXT,
        "symptom": TEXT,
        "steps": ListOf(TEXT, non_empty=True),
        "expected": TEXT,
        "happened": TEXT,
        "evidence": ListOf(Obj({"text": TEXT}, {"file": PATH})),
    },
    {
        "severity": Choice(("blocker", "major", "minor", "cosmetic")),
        "oracle": Obj(
            {
                "kind": Choice(
                    ("promise", "product", "history", "comparable", "expectation", "purpose", "standard")
                ),
                "reference": TEXT,
            }
        ),
        "testers": Obj({"observations": IDS, "profiles": IDS, "models": NAMED, "seen": TIMES}),
        "precheck": TEXT,
        "arbitration": Obj({"model": TEXT, "room": TEXT, "reproduced": TIMES}),
        "interpretation": TEXT,
        "reason": TEXT,
        "duplicate_of": ID,
        "maybe_same_as": IDS,
    },
)
LESSON = Obj(
    {
        "id": ID,
        "about": Choice(("method", "product")),
        "text": TEXT,
        "method": INTEGER,
        "sessions": IDS,
    },
    {
        "product": ID,
        "public": BOOLEAN,
        "cause": Choice(("not_reached", "not_triggered", "not_noticed", "misreported")),
        "trial": Obj({"method": INTEGER, "kept": BOOLEAN}),
    },
)


def _distinct(values: list[object], path: object, place: str) -> None:
    """`place` is the location of the item `{}`. The values are already validated."""
    for index, value in enumerate(values):
        if value in values[:index]:
            fail("error.rule_repeated", path, place.format(index))


def _needed(data: dict, name: str, by: str, path: object) -> None:
    if name not in data:
        fail("error.rule_needed_with", path, name, field=by, value=data[by])


def _only(data: dict, name: str, by: str, path: object) -> None:
    if name in data:
        fail("error.rule_forbidden_with", path, name, field=by, value=data[by])


def _product(data: dict, path: object) -> None:
    _distinct([surface["type"] for surface in data["surfaces"]], path, "surfaces[{}].type")


def _profile(data: dict, path: object) -> None:
    if data["knowledge"] == "none" and data["view"] != "window":
        fail("error.rule_none_view", path, "view")


def _scenario(data: dict, path: object) -> None:
    _distinct([measure["id"] for measure in data["measures"]], path, "measures[{}].id")


def _method(data: dict, path: object) -> None:
    for name, other in (("based_on", "change"), ("change", "based_on")):
        if name in data and other not in data:
            fail("error.rule_requires", path, name, other=other)
    if "based_on" in data and data["based_on"] >= data["version"]:
        fail("error.rule_based_on_older", path, "based_on")
    _distinct([tool["surface"] for tool in data["tools"]], path, "tools[{}].surface")


def _mission(data: dict, path: object) -> None:
    _distinct(data["traits"], path, "traits[{}]")
    if data["kind"] == "mission":
        _needed(data, "success", "kind", path)
    else:
        _only(data, "success", "kind", path)
    if "success" in data and ("command" in data["success"]) == ("answer" in data["success"]):
        fail("error.rule_one_of", path, "success", first="command", second="answer")


def _session(data: dict, path: object) -> None:
    if data["outcome"] == "blocked":
        _needed(data, "blocked", "outcome", path)
    else:
        _only(data, "blocked", "outcome", path)
    if data["ended_by"] == "blocked" and data["outcome"] != "blocked":
        fail("error.rule_ended_blocked", path, "outcome")
    if data.get("blocked", {}).get("by") == "extra_tool":
        if "invalid" not in data:
            fail("error.rule_needed_with", path, "invalid", field="blocked.by", value="extra_tool")
        if data["invalid"]["reason"] != "extra_tool":
            fail("error.rule_extra_tool", path, "invalid.reason")
    _session_kind(data, path)
    # Both have the same fixed format, so the order of the texts is the order in time.
    if data["ended"] < data["started"]:
        fail("error.rule_ended_first", path, "ended")


def _session_kind(data: dict, path: object) -> None:
    """What the real state can say, and what counts as an outcome, by the kind of the mission."""
    kind, outcome = data["kind"], data["outcome"]
    achieved = ("completed", "struggled")
    if kind == "mission":
        if outcome in achieved and data["state_check"] != "passed":
            fail("error.rule_not_checked", path, "outcome")
        return
    if data["state_check"] != "none":
        fail("error.rule_no_check", path, "state_check", kind=kind)
    if kind == "canary":
        if outcome not in ("failed", "blocked"):
            fail("error.rule_canary_outcome", path, "outcome")
        if data.get("claimed") in achieved and "invalid" not in data:
            fail("error.rule_canary_claimed", path, "invalid", value=data["claimed"])


def _trace_step(data: dict, path: object) -> None:
    if "action" not in data and "note" not in data:
        fail("error.rule_any_of", path, "step", first="action", second="note")
    for name in ("refused", "result"):
        if name in data and "action" not in data:
            fail("error.rule_requires", path, name, other="action")
    if "refused" in data and "result" in data:
        fail("error.rule_not_both", path, "result", first="refused", second="result")


def _observation(data: dict, path: object) -> None:
    steps = data["steps"]
    for index in range(1, len(steps)):
        if steps[index] <= steps[index - 1]:
            fail("error.rule_steps_order", path, f"steps[{index}]")


def _finding(data: dict, path: object) -> None:
    for holder, name in (("testers", "seen"), ("arbitration", "reproduced")):
        if holder in data and data[holder][name]["times"] > data[holder][name]["of"]:
            fail("error.rule_times", path, f"{holder}.{name}.times")
    if "testers" not in data and "precheck" not in data:
        fail("error.rule_any_of", path, "testers", first="testers", second="precheck")
    if data["type"] == "idea":
        _only(data, "severity", "type", path)
    state = data["state"]
    if state in CONFIRMED_STATES:
        _needed(data, "oracle", "state", path)
        _needed(data, "arbitration", "state", path)
        if not data["evidence"]:
            fail("error.rule_empty_with", path, "evidence", field="state", value=state)
        if data["arbitration"]["reproduced"]["times"] == 0:
            fail("error.rule_reproduced_once", path, "arbitration.reproduced.times")
        if data["type"] != "idea":
            _needed(data, "severity", "state", path)
    elif state == "unreproduced":
        _needed(data, "arbitration", "state", path)
        if data["arbitration"]["reproduced"]["times"] != 0:
            fail("error.rule_reproduced_never", path, "arbitration.reproduced.times")
    for name, wanted in (("reason", "dismissed"), ("duplicate_of", "duplicate")):
        if state == wanted:
            _needed(data, name, "state", path)
        else:
            _only(data, name, "state", path)
    if data.get("duplicate_of") == data["id"]:
        fail("error.rule_duplicate_itself", path, "duplicate_of")
    for index, other in enumerate(data.get("maybe_same_as", ())):
        if other == data["id"]:
            fail("error.rule_duplicate_itself", path, f"maybe_same_as[{index}]")


def _lesson(data: dict, path: object) -> None:
    for name in ("product", "public"):
        if data["about"] == "product":
            _needed(data, name, "about", path)
        else:
            _only(data, name, "about", path)
    if data["about"] != "method":
        _only(data, "trial", "about", path)
    elif "trial" in data and data["trial"]["method"] <= data["method"]:
        fail("error.rule_trial_newer", path, "trial.method")


_DOCUMENTS = {
    "product": (PRODUCT, _product),
    "profile": (PROFILE, _profile),
    "scenario": (SCENARIO, _scenario),
    "method": (METHOD, _method),
    "mission": (MISSION, _mission),
    "session": (SESSION, _session),
    "observation": (OBSERVATION, _observation),
    "finding": (FINDING, _finding),
    "lesson": (LESSON, _lesson),
}
# The trace is JSON by lines: `load_trace` and `TraceWriter` handle it, not `load`, `check` and `save`.
NAMES = (*_DOCUMENTS, "trace")


def check(data: object, name: str, path: object) -> None:
    """GvbtError on the first thing that makes `data` not a `name` document; `path` is only named."""
    schema, rules = _DOCUMENTS[name]
    _check_kind(data, name, path)
    _check_body(_body(data), schema, rules, path)


def load(path: Path, name: str) -> dict[str, object]:
    data = strictjson.read(path, limit=strictjson.MAX_DEPTH)
    if data is None:
        raise GvbtError("error.file_missing", path=path)
    check(data, name, path)
    return data


def save(path: Path, data: dict[str, object]) -> None:
    """Validates, then replaces the file at once: a failure leaves the old one, or none."""
    if not isinstance(data, dict):
        raise GvbtError("error.json_not_object", path=path)
    if "format" not in data:
        fail("error.field_missing", path, "format")
    name = data["format"]
    if not isinstance(name, str) or name not in _DOCUMENTS:
        raise GvbtError("error.format_unknown", path=path, found=shown(name), known=", ".join(_DOCUMENTS))
    check(data, name, path)
    content = _encode(data, path, indent=2)
    temporary = None
    try:
        # mkstemp makes it readable by its owner only, which suits what a private product leaves behind.
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".gvbt-", suffix=".tmp")
        with open(handle, "wb") as file:
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
        temporary = None
    except (OSError, ValueError):  # ValueError: a NUL in the path
        raise GvbtError("error.file_unwritable", path=path) from None
    finally:
        if temporary is not None:
            with contextlib.suppress(OSError):
                os.unlink(temporary)


@dataclass(frozen=True)
class Trace:
    header: dict[str, object]
    steps: tuple[dict[str, object], ...]
    cut: bool  # the last line was being written when the session stopped; it is left out


def load_trace(path: Path) -> Trace:
    data = strictjson.read_bytes(path)
    if data is None:
        raise GvbtError("error.file_missing", path=path)
    # By bytes: a cut can fall inside a character, and U+2028 does not end a line.
    lines = data.split(b"\n")
    cut = bool(lines.pop())
    if not lines:
        raise GvbtError("error.trace_no_header", path=path)
    found = []
    for number, line in enumerate(lines, 1):
        where = f"{path}:{number}"
        if not line.strip():
            raise GvbtError("error.trace_blank_line", path=where)
        text = strictjson.decode(line, where, start=number == 1)
        document = strictjson.parse(text, path, number, limit=strictjson.MAX_DEPTH)
        if number == 1:
            _check_header(document, where)
        else:
            _check_step(document, number - 1, where)
        found.append(document)
    return Trace(found[0], tuple(found[1:]), cut)


class TraceWriter:
    """Creates a trace with its header and appends one line for each step."""

    def __init__(self, path: Path, header: dict[str, object]) -> None:
        self.path = path
        self._steps = 0
        _check_header(header, f"{path}:1")
        line = _encode(header, path)
        try:
            # Readable by its owner only, like what `save` writes.
            self._file = open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600))
        except FileExistsError:
            raise GvbtError("error.file_exists", path=path) from None
        except (OSError, ValueError):  # ValueError: a NUL in the path
            raise GvbtError("error.file_unwritable", path=path) from None
        try:
            self._write(line)
        except BaseException:
            self.close()
            with contextlib.suppress(OSError):
                os.unlink(path)
            raise

    def append(self, step: dict[str, object]) -> None:
        where = f"{self.path}:{self._steps + 2}"
        _check_step(step, self._steps + 1, where)
        line = _encode(step, where)
        try:
            self._write(line)
            self._steps += 1
        except BaseException:
            # The line, or part of it, may be in the file and the count not know it: nothing can follow.
            self.close()
            raise

    def close(self) -> None:
        with contextlib.suppress(OSError):
            self._file.close()

    def __enter__(self) -> "TraceWriter":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _write(self, line: bytes) -> None:
        if self._file.closed:
            raise GvbtError("error.file_unwritable", path=self.path)
        try:
            self._file.write(line)
            self._file.flush()
        except OSError:
            raise GvbtError("error.file_unwritable", path=self.path) from None


def _check_kind(data: object, name: str, path: object) -> None:
    """Before anything else: a newer version must not be reported as an unknown key."""
    if not isinstance(data, dict):
        raise GvbtError("error.json_not_object", path=path)
    if "format" not in data:
        fail("error.field_missing", path, "format")
    if data["format"] != name:
        raise GvbtError("error.format_other", path=path, found=shown(data["format"]), expected=name)
    if "format_version" not in data:
        fail("error.field_missing", path, "format_version")
    found = data["format_version"]
    if type(found) is not int or found != VERSION:
        raise GvbtError("error.format_version", path=path, found=shown(found), known=VERSION)


def _body(data: dict) -> dict:
    return {key: value for key, value in data.items() if key not in ("format", "format_version")}


def _check_body(body: dict, schema: Obj, rules: object, path: object) -> None:
    strictjson.check_depth(body, path)  # first: what follows may walk the whole value
    schema.check(body, path, "")
    rules(body, path)


def _check_header(header: object, path: object) -> None:
    _check_kind(header, "trace", path)
    _check_body(_body(header), TRACE_HEADER, lambda *_: None, path)


def _check_step(step: object, expected: int, path: object) -> None:
    if not isinstance(step, dict):
        raise GvbtError("error.json_not_object", path=path)
    _check_body(step, TRACE_STEP, _trace_step, path)
    if step["step"] != expected:
        fail("error.trace_step_order", path, "step", expected=expected)


def _encode(data: dict, path: object, indent: int | None = None) -> bytes:
    """One document and its newline."""
    try:
        text = json.dumps(data, ensure_ascii=False, allow_nan=False, indent=indent)
    except ValueError:  # a number too long to convert
        raise GvbtError("error.json_unwritable", path=path) from None
    return (text + "\n").encode("utf-8")

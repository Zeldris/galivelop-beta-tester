"""Declarative types for the documents. `check` raises on the first error, saying the file and the place."""

import json
import math
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime

from gvbt.errors import GvbtError

ID_MAX = 64
SHOWN_MAX = 40
_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_MOMENT = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", re.ASCII)
# Valid as a JSON escape, but it cannot be written as UTF-8.
_SURROGATE = re.compile("[\ud800-\udfff]")


def shown(value: object) -> str:
    """A found value as JSON writes it, cut short, for a message. It never fails."""
    try:
        text = json.dumps(value, ensure_ascii=False)
    except (ValueError, TypeError, RecursionError):  # a number too long to convert, a cycle or not JSON
        return "…"
    text = text.encode("utf-8", "backslashreplace").decode("utf-8")
    return text if len(text) <= SHOWN_MAX else text[:SHOWN_MAX] + "…"


def join(at: str, name: object) -> str:
    """The place of the field `name` of the object at `at`."""
    plain = isinstance(name, str) and len(name) <= SHOWN_MAX and re.fullmatch(r"[\w-]+", name, re.ASCII)
    part = name if plain else shown(name)
    return f"{at}.{part}" if at else part


def fail(key: str, path: object, at: str, **values: object) -> None:
    raise GvbtError(key, path=path, at=at, **values)


def _no_surrogate(value: object, path: object, at: str) -> None:
    if isinstance(value, str) and _SURROGATE.search(value):
        fail("error.value_surrogate", path, at)


@dataclass(frozen=True)
class Scalar:
    accepts: Callable[[object], bool]
    error: str  # text key of the message that says what is expected

    def check(self, value: object, path: object, at: str) -> None:
        _no_surrogate(value, path, at)
        if not self.accepts(value):
            fail(self.error, path, at)


@dataclass(frozen=True)
class Choice:
    choices: tuple[str, ...]

    def check(self, value: object, path: object, at: str) -> None:
        _no_surrogate(value, path, at)
        if not isinstance(value, str) or value not in self.choices:
            fail("error.value_choice", path, at, choices=", ".join(self.choices))


@dataclass(frozen=True)
class ListOf:
    item: object
    non_empty: bool = False
    unique: bool = False  # only for scalar items

    def check(self, value: object, path: object, at: str) -> None:
        if not isinstance(value, list):
            fail("error.value_list", path, at)
        if self.non_empty and not value:
            fail("error.value_empty_list", path, at)
        for index, item in enumerate(value):
            self.item.check(item, path, f"{at}[{index}]")
            if self.unique and item in value[:index]:
                fail("error.rule_repeated", path, f"{at}[{index}]")


@dataclass(frozen=True)
class Obj:
    """An object with these fields and no others."""

    required: Mapping[str, object]
    optional: Mapping[str, object] = field(default_factory=dict)

    def check(self, value: object, path: object, at: str) -> None:
        if not isinstance(value, dict):
            fail("error.value_object", path, at)
        fields = {**self.required, **self.optional}
        for name in value:
            if name not in fields:
                fail("error.field_unknown", path, join(at, name))
        for name, kind in fields.items():
            if name not in value:
                if name in self.required:
                    fail("error.field_missing", path, join(at, name))
                continue
            if value[name] is None:
                # Only an optional field can be left out instead.
                key = "error.value_null_required" if name in self.required else "error.value_null"
                fail(key, path, join(at, name))
            kind.check(value[name], path, join(at, name))


@dataclass(frozen=True)
class AnyObject:
    """An object with any JSON inside, null included."""

    def check(self, value: object, path: object, at: str) -> None:
        if not isinstance(value, dict):
            fail("error.value_object", path, at)
        _check_json(value, path, at)


def _check_json(value: object, path: object, at: str) -> None:
    _no_surrogate(value, path, at)
    if isinstance(value, dict):
        for name, item in value.items():
            if not isinstance(name, str):
                fail("error.value_json", path, join(at, name))
            _no_surrogate(name, path, join(at, name))
            _check_json(item, path, join(at, name))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _check_json(item, path, f"{at}[{index}]")
    elif isinstance(value, float):
        if not math.isfinite(value):
            fail("error.value_json", path, at)
    elif value is not None and not isinstance(value, (str, int)):
        fail("error.value_json", path, at)


def _is_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_id(value: object) -> bool:
    return isinstance(value, str) and len(value) <= ID_MAX and _ID.fullmatch(value) is not None


def _is_money(value: object) -> bool:
    if type(value) is float:
        return math.isfinite(value) and value >= 0
    return type(value) is int and value >= 0


def _is_moment(value: object) -> bool:
    if not isinstance(value, str) or not _MOMENT.fullmatch(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def _is_path(value: object) -> bool:
    if not isinstance(value, str) or "\\" in value or "\0" in value:
        return False
    return all(part not in ("", ".", "..") for part in value.split("/"))


TEXT = Scalar(_is_text, "error.value_text")
ID = Scalar(_is_id, "error.value_id")
# `type`, not `isinstance`: true is not a number here.
INTEGER = Scalar(lambda value: type(value) is int and value >= 1, "error.value_integer")
COUNT = Scalar(lambda value: type(value) is int and value >= 0, "error.value_count")
MONEY = Scalar(_is_money, "error.value_money")
MOMENT = Scalar(_is_moment, "error.value_moment")
PATH = Scalar(_is_path, "error.value_path")
BOOLEAN = Scalar(lambda value: type(value) is bool, "error.value_boolean")
COMMAND = ListOf(TEXT, non_empty=True)
ANY_OBJECT = AnyObject()

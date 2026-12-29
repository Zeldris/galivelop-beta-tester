"""The home folder of gvbt and its configuration file. Reading never creates anything."""

import functools
import json
import os
import stat
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from gvbt.errors import GvbtError
from gvbt.texts import SUPPORTED

FILE_NAME = "config.json"


@dataclass(frozen=True)
class Check:
    accepts: Callable[[object], bool]
    error: str  # text key of the message that says what is expected
    values: Mapping[str, str] = field(default_factory=dict)  # what that message needs besides path and name


@dataclass(frozen=True)
class Key:
    name: str
    default: object
    check: Check


LANGUAGE = Check(
    lambda value: value is None or value in SUPPORTED,
    "error.config_not_language",
    {"choices": ", ".join(SUPPORTED)},
)
# `type`, not `isinstance`: true is not an integer here.
POSITIVE_INT = Check(lambda value: type(value) is int and value >= 1, "error.config_not_positive_int")
TEXT = Check(lambda value: isinstance(value, str) and bool(value.strip()), "error.config_not_text")

KEYS = (
    Key("language", None, LANGUAGE),  # None: the environment decides
    Key("round_sessions", 10, POSITIVE_INT),
    Key("session_minutes", 30, POSITIVE_INT),
    Key("tester_model", "sonnet", TEXT),
    Key("arbiter_model", "opus", TEXT),
)


@dataclass(frozen=True)
class Config:
    home: Path
    path: Path
    exists: bool
    values: dict[str, object]  # every key, with its effective value
    from_file: frozenset[str]  # the keys the file sets


def home_folder(environ: Mapping[str, str] | None = None) -> Path:
    """`GVBT_HOME`, else `gvbt` in the XDG data folder."""
    environ = os.environ if environ is None else environ
    if environ.get("GVBT_HOME"):
        return Path(environ["GVBT_HOME"])
    data = environ.get("XDG_DATA_HOME", "")
    # The XDG specification says to ignore a relative path.
    if os.path.isabs(data):
        return Path(data) / "gvbt"
    home = environ.get("HOME")
    try:
        user = Path(home) if home else Path.home()
    except RuntimeError:  # HOME is not set and the user has no passwd entry
        raise GvbtError("error.no_home") from None
    return user / ".local" / "share" / "gvbt"


def load(environ: Mapping[str, str] | None = None) -> Config:
    """The effective configuration; GvbtError when the file cannot be trusted as a whole."""
    home = home_folder(environ)
    path = home / FILE_NAME
    found = _read(path)
    values = {key.name: key.default for key in KEYS}
    if found is None:
        return Config(home, path, False, values, frozenset())
    known = {key.name: key for key in KEYS}
    for name, value in found.items():
        # Strict: a typo must not silently drop a cap.
        if name not in known:
            raise GvbtError("error.config_unknown_key", path=path, name=repr(name), known=", ".join(known))
        check = known[name].check
        if not check.accepts(value):
            raise GvbtError(check.error, path=path, name=name, **check.values)
        values[name] = value
    return Config(home, path, True, values, frozenset(found))


def _read(path: Path) -> dict[str, object] | None:
    """The object in the file, or None when there is no file."""
    try:
        # Looked at before opening: reading a FIFO would wait for someone to write to it.
        mode = path.stat().st_mode
        if stat.S_ISDIR(mode):
            raise GvbtError("error.config_is_folder", path=path)
        if not stat.S_ISREG(mode):
            raise GvbtError("error.config_not_file", path=path)
        data = path.read_bytes()
    except FileNotFoundError:
        if path.is_symlink():
            raise GvbtError("error.config_unreadable", path=path) from None
        return None
    except OSError:
        raise GvbtError("error.config_unreadable", path=path) from None
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise GvbtError("error.config_not_utf8", path=path) from None
    try:
        found = json.loads(
            text,
            object_pairs_hook=functools.partial(_unique, path),
            parse_constant=functools.partial(_reject_constant, path),
        )
    except json.JSONDecodeError as error:
        raise GvbtError("error.config_bad_json", path=path, line=error.lineno, column=error.colno) from None
    except (ValueError, RecursionError):  # a number too long to convert, or nesting too deep
        raise GvbtError("error.config_unparsable", path=path) from None
    if not isinstance(found, dict):
        raise GvbtError("error.config_not_object", path=path)
    return found


def _unique(path: Path, pairs: list[tuple[str, object]]) -> dict[str, object]:
    found: dict[str, object] = {}
    for name, value in pairs:
        if name in found:
            raise GvbtError("error.config_repeated_key", path=path, name=repr(name))
        found[name] = value
    return found


def _reject_constant(path: Path, constant: str) -> None:
    raise GvbtError("error.config_constant", path=path, value=constant)

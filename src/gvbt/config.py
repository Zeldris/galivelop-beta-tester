"""The home folder of gvbt and its configuration file. Reading never creates anything."""

import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from gvbt import strictjson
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
    found = strictjson.read(path)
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

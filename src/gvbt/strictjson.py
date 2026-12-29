"""The one strict reader of JSON: one object, no repeated keys, no NaN, no surprises in the file."""

import functools
import json
import stat
from pathlib import Path

from gvbt.errors import GvbtError


def read(path: Path) -> dict[str, object] | None:
    """The object in the file, or None when there is no file."""
    data = read_bytes(path)
    return None if data is None else parse(decode(data, path), path)


def read_bytes(path: Path) -> bytes | None:
    """The content of a regular file, or None when there is no file."""
    try:
        # Looked at before opening: reading a FIFO would wait for someone to write to it.
        mode = path.stat().st_mode
        if stat.S_ISDIR(mode):
            raise GvbtError("error.file_is_folder", path=path)
        if not stat.S_ISREG(mode):
            raise GvbtError("error.file_not_regular", path=path)
        return path.read_bytes()
    except FileNotFoundError:
        if path.is_symlink():
            raise GvbtError("error.file_unreadable", path=path) from None
        return None
    except OSError:
        raise GvbtError("error.file_unreadable", path=path) from None


def decode(data: bytes, path: object, start: bool = True) -> str:
    """UTF-8; a byte order mark is only skipped at the `start` of the file."""
    try:
        return data.decode("utf-8-sig" if start else "utf-8")
    except UnicodeDecodeError:
        raise GvbtError("error.file_not_utf8", path=path) from None


def parse(text: str, path: object, line: int | None = None) -> dict[str, object]:
    """The object in `text`; `line` says which line of `path` it is, when it is only one."""
    where = path if line is None else f"{path}:{line}"
    try:
        found = json.loads(
            text,
            object_pairs_hook=functools.partial(_unique, where),
            parse_constant=functools.partial(_reject_constant, where),
        )
    except json.JSONDecodeError as error:
        number = error.lineno if line is None else line
        raise GvbtError("error.json_bad", path=where, line=number, column=error.colno) from None
    except (ValueError, RecursionError):  # a number too long to convert, or nesting too deep
        raise GvbtError("error.json_unparsable", path=where) from None
    if not isinstance(found, dict):
        raise GvbtError("error.json_not_object", path=where)
    return found


def _unique(path: object, pairs: list[tuple[str, object]]) -> dict[str, object]:
    found: dict[str, object] = {}
    for name, value in pairs:
        if name in found:
            raise GvbtError("error.json_repeated_key", path=path, name=repr(name))
        found[name] = value
    return found


def _reject_constant(path: object, constant: str) -> None:
    raise GvbtError("error.json_constant", path=path, value=constant)

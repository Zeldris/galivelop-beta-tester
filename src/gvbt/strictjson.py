"""The one strict reader of JSON: one object, no repeated keys, no NaN, no surprises in the file."""

import functools
import json
import re
import stat
from pathlib import Path

from gvbt.errors import GvbtError

MAX_DEPTH = 64  # nesting levels of a document; the outer object is one
# Brackets, skipping strings whole. A string left open takes the rest: the parser will say what is wrong.
_BRACKETS = re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"?|[\[\]{}]', re.DOTALL)


def read(path: Path, limit: int | None = None) -> dict[str, object] | None:
    """The object in the file, or None when there is no file."""
    data = read_bytes(path)
    return None if data is None else parse(decode(data, path), path, limit=limit)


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
    except (OSError, ValueError):  # ValueError: a NUL in the path
        raise GvbtError("error.file_unreadable", path=path) from None


def decode(data: bytes, path: object, start: bool = True) -> str:
    """UTF-8; a byte order mark is only skipped at the `start` of the file."""
    try:
        return data.decode("utf-8-sig" if start else "utf-8")
    except UnicodeDecodeError:
        raise GvbtError("error.file_not_utf8", path=path) from None


def parse(text: str, path: object, line: int | None = None, limit: int | None = None) -> dict[str, object]:
    """The object in `text`; `line` says which line of `path` it is, when it is only one.

    `limit` refuses deeper nesting, before parsing: the answer does not depend on the stack of the caller.
    """
    where = path if line is None else f"{path}:{line}"
    if limit is not None:
        _check_text_depth(text, where, limit)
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


def check_depth(value: object, path: object) -> None:
    """The same limit as reading, for a value about to be written; a cycle goes over it too."""
    pending = [(value, 1)]
    while pending:
        item, depth = pending.pop()
        if isinstance(item, (dict, list)):
            if depth > MAX_DEPTH:
                raise GvbtError("error.json_too_deep", path=path, limit=MAX_DEPTH)
            pending.extend((child, depth + 1) for child in (item.values() if isinstance(item, dict) else item))


def _check_text_depth(text: str, path: object, limit: int) -> None:
    depth = 0
    for match in _BRACKETS.finditer(text):
        if match[0] in ("{", "["):
            depth += 1
            if depth > limit:
                raise GvbtError("error.json_too_deep", path=path, limit=limit)
        elif match[0] in ("}", "]"):
            depth -= 1


def _unique(path: object, pairs: list[tuple[str, object]]) -> dict[str, object]:
    found: dict[str, object] = {}
    for name, value in pairs:
        if name in found:
            raise GvbtError("error.json_repeated_key", path=path, name=repr(name))
        found[name] = value
    return found


def _reject_constant(path: object, constant: str) -> None:
    raise GvbtError("error.json_constant", path=path, value=constant)

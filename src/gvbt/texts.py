"""User-visible texts and the choice of their language.

Only what is printed for a person goes through here: machine-readable output is never translated.
"""

import json
import os
from collections.abc import Mapping
from importlib import resources

SUPPORTED = ("es", "en")
DEFAULT = "en"
# POSIX: the first one of these that is not empty decides.
LOCALE_VARIABLES = ("LC_ALL", "LC_MESSAGES", "LANG")


def _code(value: str) -> str:
    """es_ES.UTF-8, es-ES, es@euro -> es"""
    return value.split(".")[0].split("@")[0].replace("-", "_").split("_")[0].lower()


def choose_language(
    option: str | None = None, configured: object = None, environ: Mapping[str, str] | None = None
) -> str:
    """`--lang` (`option`), then `GVBT_LANG`, then the configuration (`configured`), then the locale."""
    if option in SUPPORTED:
        return option
    environ = os.environ if environ is None else environ
    own = _code(environ.get("GVBT_LANG", ""))
    if own in SUPPORTED:
        return own
    if configured in SUPPORTED:
        return configured
    for name in LOCALE_VARIABLES:
        value = environ.get(name, "")
        if value:
            code = _code(value)
            return code if code in SUPPORTED else DEFAULT
    return DEFAULT


def load_catalog(language: str) -> dict[str, str]:
    """The key -> template catalog of a supported language."""
    path = resources.files("gvbt") / "locales" / f"{language}.json"
    return json.loads(path.read_text(encoding="utf-8"))


class Texts:
    """The texts of one language: `texts(key, name=value)`."""

    def __init__(self, language: str) -> None:
        self.language = language
        self._catalog = load_catalog(language)

    def __call__(self, key: str, **values: object) -> str:
        """The text of `key`; an unknown key or a missing placeholder raises KeyError."""
        return self._catalog[key].format(**values)

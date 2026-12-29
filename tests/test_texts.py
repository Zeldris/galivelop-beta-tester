"""Catalog parity, use of every key and language choice."""

import ast
import re
import string
import unittest
from pathlib import Path

from gvbt.texts import SUPPORTED, Texts, choose_language, load_catalog

SOURCES = Path(__file__).resolve().parent.parent / "src" / "gvbt"
# Text keys are written as literals, so they can be found in the code.
KEY = re.compile(r"(cli|error)\.[a-z0-9_]+")
# Keys whose text is legitimately the same in two languages.
SAME_IN_BOTH = {"cli.setting"}


def placeholders(template: str) -> list[str]:
    return sorted(name for _, name, _, _ in string.Formatter().parse(template) if name is not None)


def keys_in_code() -> set[str]:
    return {
        node.value
        for source in SOURCES.glob("*.py")
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8")))
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and KEY.fullmatch(node.value)
    }


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.catalogs = {language: load_catalog(language) for language in SUPPORTED}
        self.reference = self.catalogs[SUPPORTED[0]]

    def test_same_keys(self):
        for language, catalog in self.catalogs.items():
            self.assertEqual(set(catalog), set(self.reference), f"keys of {language}")

    def test_same_named_placeholders(self):
        for language, catalog in self.catalogs.items():
            for key, template in catalog.items():
                names = placeholders(template)
                self.assertEqual(names, placeholders(self.reference[key]), f"{language}: {key}")
                for name in names:
                    self.assertTrue(name.isidentifier(), f"{language}: {key} has a positional placeholder")

    def test_translated(self):
        same = {k for k, v in self.catalogs["es"].items() if self.catalogs["en"][k] == v}
        self.assertEqual(same - SAME_IN_BOTH, set())

    def test_catalog_and_code_have_the_same_keys(self):
        used = keys_in_code()
        self.assertEqual(used - set(self.reference), set(), "used but not in the catalog")
        self.assertEqual(set(self.reference) - used, set(), "in the catalog but not used")

    def test_unknown_key_raises(self):
        with self.assertRaisesRegex(KeyError, "no.such.key"):
            Texts("en")("no.such.key")

    def test_missing_placeholder_raises(self):
        with self.assertRaisesRegex(KeyError, "path"):
            Texts("en")("cli.config_home", other="x")


class LanguageChoiceTest(unittest.TestCase):
    def test_cases(self):
        cases = [
            # option, configured, environment, expected
            (None, None, {}, "en"),
            (None, None, {"LANG": "es_ES.UTF-8"}, "es"),
            (None, None, {"LANG": "es-ES"}, "es"),
            (None, None, {"LANG": "es@euro"}, "es"),
            (None, None, {"LANG": "C"}, "en"),
            (None, None, {"LANG": "fr_FR.UTF-8"}, "en"),
            ("es", "en", {"GVBT_LANG": "en", "LC_ALL": "en_US"}, "es"),
            ("en", "es", {"GVBT_LANG": "es"}, "en"),
            (None, "en", {"GVBT_LANG": "es", "LC_ALL": "en_US"}, "es"),
            (None, "es", {"GVBT_LANG": "es_ES.UTF-8"}, "es"),
            (None, "es", {"LC_ALL": "en_US"}, "es"),
            (None, "es", {"GVBT_LANG": "fr", "LANG": "en_US"}, "es"),
            (None, "es", {"GVBT_LANG": ""}, "es"),
            ("fr", None, {"LANG": "es_ES"}, "es"),
            (None, "fr", {"LANG": "es_ES"}, "es"),
            (None, None, {"GVBT_LANG": "fr", "LANG": "es_ES"}, "es"),
            (None, None, {"LC_ALL": "es_ES", "LC_MESSAGES": "en_US"}, "es"),
            (None, None, {"LC_MESSAGES": "es_ES", "LANG": "en_US"}, "es"),
            (None, None, {"LC_ALL": "", "LC_MESSAGES": "", "LANG": "es_ES"}, "es"),
            (None, None, {"LC_ALL": "C", "LANG": "es_ES"}, "en"),
            (None, None, {"LC_MESSAGES": "fr_FR", "LANG": "es_ES"}, "en"),
        ]
        for option, configured, environ, expected in cases:
            with self.subTest(option=option, configured=configured, environ=environ):
                self.assertEqual(choose_language(option, configured, environ), expected)


if __name__ == "__main__":
    unittest.main()

"""Home folder and configuration file. Every test gets its own environment and temporary folder."""

import os
import signal
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gvbt import config
from gvbt.errors import GvbtError
from gvbt.texts import SUPPORTED, Texts

DEFAULTS = {
    "language": None,
    "round_sessions": 10,
    "session_minutes": 30,
    "tester_model": "sonnet",
    "arbiter_model": "opus",
}


class HomeFolderTest(unittest.TestCase):
    def test_cases(self):
        fallback = Path("/h/.local/share/gvbt")
        cases = [
            ({"GVBT_HOME": "/g", "XDG_DATA_HOME": "/x", "HOME": "/h"}, Path("/g")),
            ({"GVBT_HOME": "", "XDG_DATA_HOME": "/x", "HOME": "/h"}, Path("/x/gvbt")),
            ({"XDG_DATA_HOME": "/x", "HOME": "/h"}, Path("/x/gvbt")),
            ({"XDG_DATA_HOME": "relative", "HOME": "/h"}, fallback),
            ({"XDG_DATA_HOME": "", "HOME": "/h"}, fallback),
            ({"HOME": "/h"}, fallback),
        ]
        for environ, expected in cases:
            with self.subTest(environ=environ):
                self.assertEqual(config.home_folder(environ), expected)

    def test_no_home_folder_at_all(self):
        # What Path.home() does without HOME for a user that has no passwd entry.
        with mock.patch.object(Path, "home", side_effect=RuntimeError), self.assertRaises(GvbtError) as caught:
            config.home_folder({})
        self.assertEqual(caught.exception.key, "error.no_home")


class LoadTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name) / "home"
        self.path = self.home / "config.json"
        self.environ = {"GVBT_HOME": str(self.home)}

    def load(self, content=None):
        if content is not None:
            self.home.mkdir(exist_ok=True)
            self.path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return config.load(self.environ)

    def assert_fails(self, key, content=None, **values):
        with self.assertRaises(GvbtError) as caught:
            self.load(content)
        error = caught.exception
        self.assertEqual(error.key, key)
        self.assertEqual(error.values["path"], self.path)
        for name, value in values.items():
            self.assertEqual(error.values[name], value)
        for language in SUPPORTED:
            self.assertIn(str(self.path), Texts(language)(error.key, **error.values))

    def test_no_file_gives_the_defaults_and_creates_nothing(self):
        found = self.load()
        self.assertEqual((found.values, found.exists, found.from_file), (DEFAULTS, False, frozenset()))
        self.assertFalse(self.home.exists())

    def test_the_file_replaces_the_defaults(self):
        found = self.load('{"language": "es", "round_sessions": 1}')
        self.assertEqual(found.values, DEFAULTS | {"language": "es", "round_sessions": 1})
        self.assertEqual((found.exists, found.from_file), (True, {"language", "round_sessions"}))

    def test_null_language(self):
        self.assertIsNone(self.load('{"language": null}').values["language"])

    def test_byte_order_mark_is_accepted(self):
        self.assertEqual(self.load(b'\xef\xbb\xbf{"session_minutes": 5}').values["session_minutes"], 5)

    def test_unknown_key_is_named(self):
        self.assert_fails("error.config_unknown_key", '{"round_session": 3}', name="'round_session'")

    def test_wrong_values(self):
        cases = [
            ("language", ('"fr"', '""', "1", "[]"), "error.config_not_language"),
            ("round_sessions", ("0", "-1", "true", "1.5", "10.0", '"10"', "null"), "error.config_not_positive_int"),
            ("session_minutes", ("0", "false", "{}"), "error.config_not_positive_int"),
            ("tester_model", ('""', '"  "', "1", "null"), "error.config_not_text"),
            ("arbiter_model", ('"\\n"', "[]"), "error.config_not_text"),
        ]
        for name, values, key in cases:
            for value in values:
                with self.subTest(name=name, value=value):
                    self.assert_fails(key, f'{{"{name}": {value}}}', name=name)

    def test_invalid_json(self):
        for content in ("", "{", "{'a': 1}", '{"round_sessions": 1,}'):
            with self.subTest(content=content):
                self.assert_fails("error.config_bad_json", content)

    def test_number_too_long_to_convert(self):
        self.assert_fails("error.config_unparsable", '{"round_sessions": ' + "9" * 10000 + "}")

    def test_nesting_too_deep(self):
        # Raised by hand: how deep is too deep depends on the version of Python and on the size of the stack.
        with mock.patch.object(config.json, "loads", side_effect=RecursionError):
            with self.assertRaises(GvbtError) as caught:
                self.load("[[]]")
        self.assertEqual(caught.exception.key, "error.config_unparsable")

    def test_nan_and_infinity(self):
        for constant in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(constant=constant):
                self.assert_fails("error.config_constant", f'{{"round_sessions": {constant}}}', value=constant)

    def test_repeated_key(self):
        content = '{"round_sessions": 1, "round_sessions": 2}'
        self.assert_fails("error.config_repeated_key", content, name="'round_sessions'")

    def test_not_an_object(self):
        for content in ("[]", "1", '"a"', "null"):
            with self.subTest(content=content):
                self.assert_fails("error.config_not_object", content)

    def test_not_utf8(self):
        self.assert_fails("error.config_not_utf8", '{"tester_model": "ñ"}'.encode("latin-1"))

    def test_a_folder_in_its_place(self):
        self.path.mkdir(parents=True)
        self.assert_fails("error.config_is_folder")

    def test_a_file_in_place_of_the_home_folder(self):
        self.home.write_text("")
        self.assert_fails("error.config_unreadable")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs FIFOs")
    def test_a_fifo_in_its_place(self):
        self.home.mkdir()
        os.mkfifo(self.path)

        def late(*_):
            raise TimeoutError("reading the FIFO blocked")

        self.addCleanup(signal.signal, signal.SIGALRM, signal.signal(signal.SIGALRM, late))
        self.addCleanup(signal.alarm, 0)
        signal.alarm(10)
        self.assert_fails("error.config_not_file")

    def test_the_languages_of_the_message_are_the_supported_ones(self):
        self.assert_fails("error.config_not_language", '{"language": "fr"}', choices=", ".join(SUPPORTED))

    def test_a_link_to_nothing(self):
        self.home.mkdir()
        self.path.symlink_to(self.home / "missing")
        self.assert_fails("error.config_unreadable")

    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs a user that permissions stop")
    def test_unreadable(self):
        self.home.mkdir()
        self.path.write_text("{}")
        self.path.chmod(0)
        self.assert_fails("error.config_unreadable")


if __name__ == "__main__":
    unittest.main()

"""The strict reader, file and line. The cases of a whole file are also in test_config."""

import tempfile
import unittest
from pathlib import Path

from gvbt import strictjson
from gvbt.errors import GvbtError


class StrictJsonTest(unittest.TestCase):
    def assert_fails(self, key, call, **values):
        with self.assertRaises(GvbtError) as caught:
            call()
        self.assertEqual(caught.exception.key, key)
        for name, value in values.items():
            self.assertEqual(caught.exception.values[name], value)

    def test_no_file(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(strictjson.read(Path(folder) / "none.json"))

    def test_one_line_is_named(self):
        cases = [
            ('{"a": }', "error.json_bad", {"line": 7, "column": 7}),
            ('{"a": 1, "a": 1}', "error.json_repeated_key", {"name": "'a'"}),
            ('{"a": NaN}', "error.json_constant", {"value": "NaN"}),
            ("[1]", "error.json_not_object", {}),
            ('{"a": ' + "9" * 10000 + "}", "error.json_unparsable", {}),
        ]
        for text, key, values in cases:
            with self.subTest(key=key):
                self.assert_fails(key, lambda: strictjson.parse(text, "t.jsonl", 7), path="t.jsonl:7", **values)

    def test_a_whole_file_keeps_its_own_line_numbers(self):
        self.assert_fails("error.json_bad", lambda: strictjson.parse('{\n"a": }', "f"), path="f", line=2)

    def test_byte_order_mark_only_at_the_start(self):
        self.assertEqual(strictjson.decode(b"\xef\xbb\xbfx", "f"), "x")
        self.assertEqual(strictjson.decode(b"\xef\xbb\xbfx", "f", start=False), "\ufeffx")


if __name__ == "__main__":
    unittest.main()

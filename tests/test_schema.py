"""The declarative types: what each one takes, and the place it names when it does not."""

import json
import unittest

from gvbt import schema
from gvbt.errors import GvbtError
from gvbt.texts import SUPPORTED, Texts


class SchemaTest(unittest.TestCase):
    def assert_fails(self, kind, value, key, at="x"):
        with self.assertRaises(GvbtError) as caught:
            kind.check(value, "f.json", "x")
        error = caught.exception
        self.assertEqual((error.key, error.values["at"], error.values["path"]), (key, at, "f.json"))
        for language in SUPPORTED:
            self.assertIn("f.json", Texts(language)(error.key, **error.values))

    def test_scalars(self):
        cases = [
            (schema.TEXT, "error.value_text", ["a", " a ", "a\u2028b"], ["", "  ", "\n\u2028", 1, True, [], None]),
            (
                schema.ID,
                "error.value_id",
                ["a", "a-1", "1", "a" * 64],
                ["a" * 65, "a\n", "-a", "a-", "a--b", "A", "é", "a_b", "a b", "", "١", 1],
            ),
            (schema.INTEGER, "error.value_integer", [1, 10**30], [0, -1, True, 1.0, "1", None]),
            (schema.COUNT, "error.value_count", [0, 1], [-1, False, 0.0, "0"]),
            (
                schema.MONEY,
                "error.value_money",
                [0, 0.0, 1.5, 3],
                [-1, -0.01, True, float("nan"), float("inf"), json.loads("1e999"), "1"],
            ),
            (
                schema.MOMENT,
                "error.value_moment",
                ["2026-12-29T19:00:00Z", "2028-02-29T00:00:00Z"],
                [
                    "2026-02-30T19:00:00Z",
                    "2026-02-29T00:00:00Z",
                    "2026-12-29T24:00:00Z",
                    "2026-12-29T23:59:60Z",
                    "2026-12-29T19:00:00",
                    "2026-12-29T19:00:00+00:00",
                    "2026-12-29T19:00:00.5Z",
                    "2026-12-29 19:00:00Z",
                    "2026-12-29T19:00:00Z\n",
                    "2026-1-9T19:00:00Z",
                    "٢٠٢٦-12-29T19:00:00Z",
                    0,
                ],
            ),
            (
                schema.PATH,
                "error.value_path",
                ["a", "a/b.png", ".hidden/..a", "a b"],
                ["", "/a", "..", "a/../b", ".", "./a", "a/.", "a//b", "a/", "a\\b", "a\0b", 1],
            ),
            (schema.BOOLEAN, "error.value_boolean", [True, False], [0, 1, "true", None]),
            (schema.Choice(("a", "b")), "error.value_choice", ["a"], ["c", "A", "", 1, True, ["a"]]),
        ]
        for kind, key, good, bad in cases:
            for value in good:
                with self.subTest(key=key, value=value):
                    kind.check(value, "f.json", "x")
            for value in bad:
                with self.subTest(key=key, value=value):
                    self.assert_fails(kind, value, key)

    def test_lone_surrogates(self):
        value = json.loads('"a\\ud800"')
        for kind in (schema.TEXT, schema.ID, schema.PATH, schema.Choice(("a",))):
            with self.subTest(kind=kind):
                self.assert_fails(kind, value, "error.value_surrogate")
        self.assert_fails(schema.ANY_OBJECT, {"a": [value]}, "error.value_surrogate", "x.a[0]")
        self.assert_fails(schema.ANY_OBJECT, {value: 1}, "error.value_surrogate", 'x."a\\ud800"')
        schema.TEXT.check(json.loads('"\\ud83d\\ude00"'), "f.json", "x")

    def test_lists(self):
        kind = schema.ListOf(schema.INTEGER, non_empty=True)
        self.assert_fails(kind, [], "error.value_empty_list")
        self.assert_fails(kind, (1,), "error.value_list")
        self.assert_fails(kind, [1, 0, 0], "error.value_integer", "x[1]")
        self.assert_fails(schema.COMMAND, ["ls", " "], "error.value_text", "x[1]")
        schema.ListOf(schema.TEXT).check([], "f.json", "x")

    def test_objects(self):
        kind = schema.Obj({"a": schema.ListOf(schema.Obj({"b": schema.TEXT}))}, {"c": schema.TEXT})
        kind.check({"a": [{"b": "y"}]}, "f.json", "x")
        cases = [
            ([], "error.value_object", "x"),
            ({}, "error.field_missing", "x.a"),
            ({"a": [], "d": 1}, "error.field_unknown", "x.d"),
            ({"a": [], "d d": 1}, "error.field_unknown", 'x."d d"'),
            ({"a": [], 1: 1}, "error.field_unknown", "x.1"),
            ({"a": [], "c": None}, "error.value_null", "x.c"),
            ({"a": None}, "error.value_null_required", "x.a"),
            ({"a": [{"b": ""}]}, "error.value_text", "x.a[0].b"),
        ]
        for value, key, at in cases:
            with self.subTest(value=value):
                self.assert_fails(kind, value, key, at)

    def test_unique_items(self):
        kind = schema.ListOf(schema.ID, unique=True)
        kind.check(["a", "b"], "f.json", "x")
        self.assert_fails(kind, ["a", "b", "a"], "error.rule_repeated", "x[2]")

    def test_shown(self):
        cases = [(None, "null"), (True, "true"), ("é", '"é"'), ([1], "[1]"), (10**5000, "…"), ({1}, "…")]
        for value, expected in cases:
            self.assertEqual(schema.shown(value), expected)
        self.assertEqual(schema.shown("a" * 100), '"' + "a" * 39 + "…")
        self.assertEqual(schema.join("x", "a" * 100), 'x."' + "a" * 39 + "…")
        self.assertEqual(schema.join("x", 10**5000), "x.…")

    def test_any_object(self):
        schema.ANY_OBJECT.check({"a": [None, True, 1.5, "", {}]}, "f.json", "x")
        self.assert_fails(schema.ANY_OBJECT, [], "error.value_object")
        for value in (float("inf"), float("nan"), (1,), {1}, b"a"):
            with self.subTest(value=value):
                self.assert_fails(schema.ANY_OBJECT, {"a": value}, "error.value_json", "x.a")
        self.assert_fails(schema.ANY_OBJECT, {"a": {1: 2}}, "error.value_json", "x.a.1")


if __name__ == "__main__":
    unittest.main()

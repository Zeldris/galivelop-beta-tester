"""The ten formats, with `docs/formatos.md` as the fixture: its examples and its tables."""

import copy
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gvbt import formats
from gvbt.errors import GvbtError
from gvbt.schema import ListOf, Obj
from gvbt.texts import SUPPORTED, Texts

DOCUMENT = (Path(__file__).resolve().parent.parent / "docs" / "formatos.md").read_text(encoding="utf-8")
SECTIONS = {
    "Producto": "product",
    "Perfil": "profile",
    "Escenario": "scenario",
    "Método": "method",
    "Misión": "mission",
    "Sesión": "session",
    "Rastro": "trace",
    "Observación": "observation",
    "Hallazgo": "finding",
    "Lección": "lesson",
}


def sections():
    parts = re.split(r"^## (.+)$", DOCUMENT, flags=re.MULTILINE)
    return {SECTIONS[title]: body for title, body in zip(parts[1::2], parts[2::2]) if title in SECTIONS}


def blocks(body, language):
    return re.findall(rf"^```{language}\n(.*?)^```$", body, flags=re.MULTILINE | re.DOTALL)


def tables(body):
    """Each table of fields as {field: required}."""
    found = []
    for line in body.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells[0].startswith("Campo"):
            found.append({})
        elif cells[0].startswith("`"):
            for name in re.findall(r"`([^`]+)`", cells[0]):
                for expanded in [name.replace("*", role) for role in ("tester", "arbiter")] if "*" in name else [name]:
                    assert expanded not in found[-1], expanded
                    found[-1][expanded] = {"Sí": True, "No": False}[cells[2]]
    return found


def declared(kind, leaves, prefix=""):
    """The fields of a declaration as {field: required}; those in `leaves` are not opened."""
    found = {}
    for required, fields in ((True, kind.required), (False, kind.optional)):
        for name, inner in fields.items():
            path = prefix + name
            found[path] = required
            if path in leaves:
                continue
            if isinstance(inner, ListOf):
                inner, path = inner.item, path + "[]"
            if isinstance(inner, Obj):
                found |= declared(inner, leaves, path + ".")
    return found


EXAMPLES = {name: json.loads(blocks(body, "json")[0]) for name, body in sections().items() if name != "trace"}
TRACE_LINES = [json.loads(line) for line in blocks(sections()["trace"], "jsonl")[0].splitlines()]


def example(name, **changes):
    """A copy of the example; a change of `...` removes the field."""
    data = copy.deepcopy(EXAMPLES[name]) | changes
    return {key: value for key, value in data.items() if value is not ...}


class Failures(unittest.TestCase):
    def assert_error(self, key, call, **values):
        with self.assertRaises(GvbtError) as caught:
            call()
        error = caught.exception
        self.assertEqual(error.key, key, error.values)
        for name, value in values.items():
            self.assertEqual(error.values[name], value)
        for language in SUPPORTED:
            self.assertIn(str(error.values["path"]), Texts(language)(error.key, **error.values))

    def assert_invalid(self, data, key, at, name=None):
        name = name or data["format"]
        self.assert_error(key, lambda: formats.check(data, name, "f.json"), at=at, path="f.json")

    def assert_valid(self, data):
        formats.check(data, data["format"], "f.json")


class DocumentTest(Failures):
    def test_every_format_has_its_section_and_one_example(self):
        self.assertEqual(set(sections()), set(formats.NAMES))
        self.assertEqual(len(formats.NAMES), 10)
        self.assertEqual(len(re.findall(r"^```json", DOCUMENT, flags=re.MULTILINE)), 10)
        for name, data in EXAMPLES.items():
            with self.subTest(name=name):
                self.assertEqual(data["format"], name)
                self.assert_valid(data)

    def test_tables_match_the_declarations(self):
        leaves = {
            "profile": {"name"},
            "scenario": {"name"},
            "mission": {"traits"},
            "session": {"profile", "mission", "scenario", "traits", "model"},
            "finding": {"product", "testers.seen", "arbitration.reproduced"},
        }
        for name, body in sections().items():
            with self.subTest(name=name):
                found = tables(body)
                if name == "trace":
                    self.assertEqual(found[0], declared(formats.TRACE_HEADER, set()))
                    self.assertEqual(found[1], declared(formats.TRACE_STEP, set()))
                    self.assertEqual(len(found), 2)
                    continue
                schema = getattr(formats, name.upper())
                self.assertEqual(found[0], declared(schema, leaves.get(name, set())))
                if name == "mission":
                    expected = declared(formats.TRAITS, set())
                    del expected["viewport"]  # the table only lists what is inside
                    self.assertEqual(found[1], expected)
                self.assertEqual(len(found), 2 if name == "mission" else 1)

    def test_shorthand_types(self):
        self.assertEqual(set(formats.NAMES_BY_LANGUAGE.required), set(SUPPORTED))
        for kind, names in (
            (formats.REFERENCE, ["id", "version"]),
            (formats.TESTED_PRODUCT, ["id", "version"]),
            (formats.TIMES, ["times", "of"]),
        ):
            self.assertEqual((list(kind.required), dict(kind.optional)), (names, {}))

    def test_examples_use_every_optional_field(self):
        # The rest cannot be in the same document as what the example shows.
        excluded = {"finding": {"reason", "duplicate_of"}, "lesson": {"product", "public"}}
        for name, data in EXAMPLES.items():
            with self.subTest(name=name):
                schema = getattr(formats, name.upper())
                self.assertEqual(set(schema.optional) - set(data), excluded.get(name, set()))
        used = {key for step in TRACE_LINES[1:] for key in step}
        self.assertLessEqual(set(formats.TRACE_STEP.optional), used)


class KindTest(Failures):
    def test_format_and_version_go_first(self):
        self.assert_error("error.json_not_object", lambda: formats.check([], "lesson", "f"))
        self.assert_invalid(example("lesson", format=...), "error.field_missing", "format", "lesson")
        self.assert_invalid(example("lesson", format_version=...), "error.field_missing", "format_version")
        other = example("lesson", new=1)
        self.assert_error("error.format_other", lambda: formats.check(other, "finding", "f"), found="'lesson'")
        for version in (2, 0, True, 1.0, "1", None):
            with self.subTest(version=version):
                data = example("lesson", format_version=version, new=1, id=None)
                self.assert_error(
                    "error.format_version", lambda: formats.check(data, "lesson", "f"), found=repr(version)
                )

    def test_trace_is_not_a_document(self):
        with self.assertRaisesRegex(KeyError, "trace"):
            formats.check(TRACE_LINES[0], "trace", "f")

    def test_unknown_and_nested_places(self):
        data = example("mission")
        data["traits"][1]["viewport"]["width"] = True
        self.assert_invalid(data, "error.value_integer", "traits[1].viewport.width")
        self.assert_invalid(example("product", extra=1), "error.field_unknown", "extra")
        self.assert_invalid(example("product", scenarios=None), "error.value_null", "scenarios")

    def test_too_deep(self):
        data = copy.deepcopy(TRACE_LINES[1])
        deep = []
        for _ in range(100000):
            deep = [deep]
        data["action"]["arguments"] = {"a": deep}
        with tempfile.TemporaryDirectory() as folder:
            with formats.TraceWriter(Path(folder) / "t", TRACE_LINES[0]) as writer:
                self.assert_error("error.json_unparsable", lambda: writer.append(data))


class RuleTest(Failures):
    def test_repeated(self):
        surface = EXAMPLES["product"]["surfaces"][0]
        data = example("product", surfaces=[surface, surface | {"entry": "other"}])
        self.assert_invalid(data, "error.rule_repeated", "surfaces[1].type")
        self.assert_valid(example("product", surfaces=[surface, surface | {"type": "docs"}]))

        measure = EXAMPLES["scenario"]["measures"][0]
        data = example("scenario", measures=[measure, measure | {"what": "other"}])
        self.assert_invalid(data, "error.rule_repeated", "measures[1].id")
        self.assert_valid(example("scenario", measures=[measure, measure | {"id": "other"}]))

        tool = EXAMPLES["method"]["tools"][0]
        data = example("method", tools=[tool, tool | {"actions": ["x"]}])
        self.assert_invalid(data, "error.rule_repeated", "tools[1].surface")
        data = example("method", tools=[tool | {"actions": ["a", "b", "a"]}])
        self.assert_invalid(data, "error.rule_repeated", "tools[0].actions[2]")
        self.assert_valid(example("method", tools=[tool, tool | {"surface": "docs"}]))

        trait = EXAMPLES["mission"]["traits"][0]
        data = example("mission", traits=[trait, copy.deepcopy(trait)])
        self.assert_invalid(data, "error.rule_repeated", "traits[1]")
        self.assert_valid(example("mission", traits=[trait, trait | {"patience": "low"}]))

        # Nothing forbids these.
        self.assert_valid(example("lesson", sessions=["a", "a"]))
        self.assert_valid(example("product", scenarios=["a", "a"]))

    def test_profile_view(self):
        self.assert_invalid(example("profile", view="page"), "error.rule_none_view", "view")
        self.assert_valid(example("profile", view="page", knowledge="public"))
        self.assert_valid(example("profile", gives_up=...))

    def test_method_change(self):
        self.assert_invalid(example("method", change=...), "error.rule_requires", "based_on")
        self.assert_invalid(example("method", based_on=...), "error.rule_requires", "change")
        for version in (2, 3):
            self.assert_invalid(example("method", based_on=version), "error.rule_based_on_older", "based_on")
        self.assert_valid(example("method", based_on=..., change=...))

    def test_mission_success(self):
        self.assert_invalid(example("mission", success=...), "error.rule_needed_with", "success")
        for kind in ("charter", "canary"):
            self.assert_invalid(example("mission", kind=kind), "error.rule_forbidden_with", "success")
            self.assert_valid(example("mission", kind=kind, success=...))
        for success in ({"what": "w"}, {"what": "w", "answer": "a", "command": ["true"]}):
            self.assert_invalid(example("mission", success=success), "error.rule_one_of", "success")
        self.assert_valid(example("mission", success={"what": "w", "command": ["true"]}))

    def test_session(self):
        blocked = EXAMPLES["session"]["blocked"]
        fine = {"outcome": "completed", "blocked": ...}
        self.assert_valid(example("session", **fine))
        self.assert_invalid(example("session", blocked=...), "error.rule_needed_with", "blocked")
        data = example("session", outcome="completed", blocked=blocked)
        self.assert_invalid(data, "error.rule_forbidden_with", "blocked")
        self.assert_invalid(example("session", ended_by="tool", **fine), "error.rule_tool_blocked", "outcome")
        self.assert_valid(example("session", ended_by="tool"))
        for outcome in ("completed", "struggled"):
            data = example("session", state_check="failed", outcome=outcome, blocked=...)
            self.assert_invalid(data, "error.rule_check_failed", "outcome")
        self.assert_valid(example("session", state_check="failed", outcome="failed", blocked=...))
        self.assert_valid(example("session", state_check="failed"))
        self.assert_invalid(example("session", ended="2026-12-29T18:59:59Z"), "error.rule_ended_first", "ended")
        self.assert_valid(example("session", ended="2026-12-29T19:00:00Z"))

    def test_observation_steps(self):
        for steps in ([2, 1], [1, 1], [1, 3, 3]):
            at = f"steps[{len(steps) - 1}]"
            self.assert_invalid(example("observation", steps=steps), "error.rule_steps_order", at)
        self.assert_valid(example("observation", steps=[2, 5]))
        self.assert_invalid(example("observation", steps=[1, True]), "error.value_integer", "steps[1]")

    def test_finding_who_found_it(self):
        self.assert_invalid(example("finding", testers=..., precheck=...), "error.rule_any_of", "testers")
        self.assert_valid(example("finding", testers=...))
        self.assert_valid(example("finding", precheck=...))

    def test_finding_times(self):
        for holder, name in (("testers", "seen"), ("arbitration", "reproduced")):
            value = copy.deepcopy(EXAMPLES["finding"][holder])
            value[name] = {"times": 4, "of": 3}
            self.assert_invalid(
                example("finding", **{holder: value}), "error.rule_times", f"{holder}.{name}.times"
            )
            value[name] = {"times": 1, "of": 0}
            self.assert_invalid(example("finding", **{holder: value}), "error.value_integer", f"{holder}.{name}.of")

    def test_finding_states(self):
        never = EXAMPLES["finding"]["arbitration"] | {"reproduced": {"times": 0, "of": 3}}
        bare = {"severity": ..., "oracle": ..., "arbitration": ..., "evidence": []}
        for state in formats.CONFIRMED_STATES:
            with self.subTest(state=state):
                self.assert_valid(example("finding", state=state))
                for name in ("oracle", "arbitration", "severity"):
                    data = example("finding", state=state, **{name: ...})
                    self.assert_invalid(data, "error.rule_needed_with", name)
                self.assert_invalid(example("finding", state=state, evidence=[]), "error.rule_needed_with", "evidence")
                data = example("finding", state=state, arbitration=never)
                self.assert_invalid(data, "error.rule_reproduced_once", "arbitration.reproduced.times")
                self.assert_valid(example("finding", state=state, type="idea", severity=...))
        self.assert_valid(example("finding", state="observed", **bare))
        self.assert_valid(example("finding", state="observed"))
        self.assert_valid(example("finding", state="unreproduced", arbitration=never))
        data = example("finding", state="unreproduced", arbitration=...)
        self.assert_invalid(data, "error.rule_needed_with", "arbitration")
        data = example("finding", state="unreproduced")
        self.assert_invalid(data, "error.rule_reproduced_never", "arbitration.reproduced.times")
        for state in ("observed", "confirmed"):
            data = example("finding", state=state, type="idea")
            self.assert_invalid(data, "error.rule_forbidden_with", "severity")

    def test_finding_reason_and_duplicate(self):
        for name, state, value in (("reason", "dismissed", "why"), ("duplicate_of", "duplicate", "demo-web-0")):
            self.assert_valid(example("finding", state=state, **{name: value}))
            self.assert_invalid(example("finding", state=state), "error.rule_needed_with", name)
            self.assert_invalid(example("finding", **{name: value}), "error.rule_forbidden_with", name)
        data = example("finding", state="duplicate", duplicate_of="demo-web-1")
        self.assert_invalid(data, "error.rule_duplicate_itself", "duplicate_of")

    def test_lesson(self):
        about = {"about": "product", "product": "demo-web", "public": False, "trial": ...}
        self.assert_valid(example("lesson", **about))
        for name in ("product", "public"):
            self.assert_invalid(example("lesson", **about | {name: ...}), "error.rule_needed_with", name)
            data = example("lesson", **{name: about[name]})
            self.assert_invalid(data, "error.rule_forbidden_with", name)
        data = example("lesson", **about | {"trial": {"method": 2, "kept": True}})
        self.assert_invalid(data, "error.rule_forbidden_with", "trial")
        for method in (1, 2):
            data = example("lesson", method=2, trial={"method": method, "kept": False})
            self.assert_invalid(data, "error.rule_trial_newer", "trial.method")
        self.assert_valid(example("lesson", trial=...))


class FileTest(Failures):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / "doc.json"

    def test_save_and_load(self):
        for name, data in EXAMPLES.items():
            with self.subTest(name=name):
                formats.save(self.path, data)
                self.assertEqual(formats.load(self.path, name), data)
        text = self.path.read_text(encoding="utf-8")
        self.assertEqual(text, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        self.assertEqual(os.listdir(self.folder), ["doc.json"])

    def test_load_failures(self):
        self.assert_error("error.file_missing", lambda: formats.load(self.path, "lesson"))
        self.path.write_text('{"format": "lesson", "format": "lesson"}')
        self.assert_error("error.json_repeated_key", lambda: formats.load(self.path, "lesson"))
        content = json.dumps(example("method")).replace('"usd": 1.5', '"usd": 1e999')
        self.path.write_text(content)
        self.assert_error("error.value_money", lambda: formats.load(self.path, "method"), at="limits.usd")
        self.path.write_text(content.replace("1e999", "Infinity"))
        self.assert_error("error.json_constant", lambda: formats.load(self.path, "method"))

    def test_save_failures_leave_the_old_file_and_nothing_else(self):
        self.path.write_text("old")
        cases = [
            ([], "error.json_not_object"),
            ({}, "error.field_missing"),
            ({"format": "trace"}, "error.format_unknown"),
            ({"format": []}, "error.format_unknown"),
            (example("lesson", text=""), "error.value_text"),
            (example("lesson", text="\ud800"), "error.value_surrogate"),
            (example("lesson", method=10**5000, trial=...), "error.json_unparsable"),
        ]
        for data, key in cases:
            with self.subTest(key=key):
                self.assert_error(key, lambda: formats.save(self.path, data))
        for target in ("replace", "fsync"):
            with mock.patch.object(formats.os, target, side_effect=OSError):
                self.assert_error("error.file_unwritable", lambda: formats.save(self.path, example("lesson")))
        with mock.patch.object(formats.os, "replace", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                formats.save(self.path, example("lesson"))
        self.assertEqual((os.listdir(self.folder), self.path.read_text()), (["doc.json"], "old"))
        missing = self.folder / "no" / "doc.json"
        self.assert_error("error.file_unwritable", lambda: formats.save(missing, example("lesson")))


class TraceTest(Failures):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "trace.jsonl"
        self.header, *self.steps = copy.deepcopy(TRACE_LINES)

    def line(self, data):
        return (json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8")

    def load(self, content):
        self.path.write_bytes(content)
        return formats.load_trace(self.path)

    def assert_trace(self, key, content, number=None, **values):
        path = self.path if number is None else f"{self.path}:{number}"
        self.assert_error(key, lambda: self.load(content), path=path, **values)

    def test_the_example(self):
        content = blocks(sections()["trace"], "jsonl")[0].encode("utf-8")
        for data in (content, b"\xef\xbb\xbf" + content, content.replace(b"\n", b"\r\n")):
            found = self.load(data)
            self.assertEqual((found.header, list(found.steps), found.cut), (self.header, self.steps, False))

    def test_only_a_header(self):
        found = self.load(self.line(self.header))
        self.assertEqual((found.steps, found.cut), ((), False))

    def test_cut_in_the_last_line(self):
        start = self.line(self.header) + self.line(self.steps[0])
        step = self.line(self.steps[1])
        inside_a_character = step.index("é".encode("utf-8")) + 1
        for tail in (step[:10], step[:-1], step[:inside_a_character], b" "):
            with self.subTest(tail=tail):
                found = self.load(start + tail)
                self.assertEqual((len(found.steps), found.cut), (1, True))

    def test_u2028_does_not_end_a_line(self):
        step = self.steps[0] | {"result": "a\u2028b\u2029c\x85d"}
        found = self.load(self.line(self.header) + self.line(step))
        self.assertEqual(found.steps, (step,))

    def test_no_header(self):
        for content in (b"", self.line(self.header)[:-1]):
            self.assert_trace("error.trace_no_header", content)

    def test_broken_files(self):
        head = self.line(self.header)
        one, two = self.line(self.steps[0]), self.line(self.steps[1])
        self.assert_trace("error.json_bad", head + b"{\n" + two, 2, line=2)
        self.assert_trace("error.json_bad", head + b"\xef\xbb\xbf" + one, 2)
        self.assert_trace("error.file_not_utf8", head + b'{"note": "\xf1"}\n', 2)
        self.assert_trace("error.trace_blank_line", head + one + b"\n" + two, 3)
        self.assert_trace("error.trace_blank_line", head + b"  \r\n", 2)
        self.assert_trace("error.trace_step_order", head + two, 2, at="step", expected=1)
        self.assert_trace("error.trace_step_order", head + one + one, 3, at="step", expected=2)
        self.assert_trace("error.json_not_object", head + b"[]\n", 2)
        self.assert_trace("error.field_missing", one, 1, at="format")
        self.assert_trace("error.format_version", self.line(self.header | {"format_version": 2, "new": 1}), 1)
        self.assert_trace("error.field_unknown", head + self.line(self.steps[0] | {"format": "trace"}), 2)
        self.assert_error("error.file_missing", lambda: formats.load_trace(self.path.parent / "none"))

    def test_step_rules(self):
        base = {"step": 1, "at": "2026-12-29T19:00:00Z"}
        action = {"tool": "t", "arguments": {"a": None}}
        cases = [
            ({}, "error.rule_any_of", "step"),
            ({"expected": "e"}, "error.rule_any_of", "step"),
            ({"note": "n", "refused": "r"}, "error.rule_requires", "refused"),
            ({"note": "n", "result": "r"}, "error.rule_requires", "result"),
            ({"action": action, "refused": "r", "result": "s"}, "error.rule_not_both", "result"),
            ({"action": action | {"arguments": []}}, "error.value_object", "action.arguments"),
            ({"note": "n", "screenshot": "../a.png"}, "error.value_path", "screenshot"),
        ]
        for extra, key, at in cases:
            with self.subTest(extra=extra):
                self.assert_trace(key, self.line(self.header) + self.line(base | extra), 2, at=at)
        for extra in ({"note": "n"}, {"action": action}, {"action": action, "note": "n", "refused": "r"}):
            self.load(self.line(self.header) + self.line(base | extra))

    def test_writer(self):
        with formats.TraceWriter(self.path, self.header) as writer:
            self.assert_error(
                "error.trace_step_order", lambda: writer.append(self.steps[1]), path=f"{self.path}:2", expected=1
            )
            writer.append(self.steps[0])
            # Flushed: it is in the file before the writer is closed.
            self.assertEqual(len(formats.load_trace(self.path).steps), 1)
            self.assert_error("error.trace_step_order", lambda: writer.append(self.steps[0]), expected=2)
            self.assert_error(
                "error.value_surrogate", lambda: writer.append(self.steps[1] | {"note": "\udc00"}), at="note"
            )
            writer.append(self.steps[1])
            writer.append(self.steps[2])
        self.assertEqual(self.path.read_bytes(), b"".join(map(self.line, TRACE_LINES)))
        self.assert_error("error.file_unwritable", lambda: writer.append(self.steps[2] | {"step": 4}))

    def test_writer_does_not_overwrite(self):
        self.path.write_text("old")
        self.assert_error("error.file_exists", lambda: formats.TraceWriter(self.path, self.header))
        self.assertEqual(self.path.read_text(), "old")

    def test_writer_leaves_nothing_on_failure(self):
        bad = self.header | {"by": "nobody"}
        self.assert_error("error.value_choice", lambda: formats.TraceWriter(self.path, bad), at="by")
        self.assertFalse(self.path.exists())
        with mock.patch.object(formats.TraceWriter, "_write", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                formats.TraceWriter(self.path, self.header)
        self.assertFalse(self.path.exists())
        missing = self.path.parent / "no" / "t"
        self.assert_error("error.file_unwritable", lambda: formats.TraceWriter(missing, self.header))

    def test_writer_stops_after_a_failed_write(self):
        writer = formats.TraceWriter(self.path, self.header)
        with mock.patch.object(writer._file, "flush", side_effect=OSError):
            self.assert_error("error.file_unwritable", lambda: writer.append(self.steps[0]))
        self.assert_error("error.file_unwritable", lambda: writer.append(self.steps[0]))


if __name__ == "__main__":
    unittest.main()

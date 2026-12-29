"""The command line. Every test gets a clean environment and a temporary GVBT_HOME."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gvbt import __version__
from gvbt.cli import main

SOURCES = str(Path(__file__).resolve().parent.parent / "src")
# argparse's own English, which must not show in Spanish.
ENGLISH = ("usage:", "positional arguments", "options:", "show this help", "error:", "expected", "invalid choice",
           "unrecognized", "ignored explicit")


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.path = self.home / "config.json"
        patcher = mock.patch.dict(os.environ, {"GVBT_HOME": str(self.home)}, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def assert_no_english(self, text):
        for fragment in ENGLISH:
            self.assertNotIn(fragment, text)

    def test_no_command_prints_the_help(self):
        for argv in ([], ["--lang", "en"], ["--json"]):
            with self.subTest(argv=argv):
                code, out, err = self.run_cli(*argv)
                self.assertEqual((code, err), (0, ""))
                self.assertIn("usage: gvbt", out)
                self.assertIn("config", out)

    def test_help_in_spanish_before_and_after_the_command(self):
        for argv in (["--lang", "es", "--help"], ["-h", "--lang=es"], ["--lang", "es", "config", "-h"],
                     ["config", "--help", "--lang", "es"], ["--help", "config", "--lang", "es"]):
            with self.subTest(argv=argv):
                code, out, err = self.run_cli(*argv)
                self.assertEqual((code, err), (0, ""))
                self.assertIn("uso: gvbt", out)
                self.assertIn("opciones:", out)
                self.assert_no_english(out)

    def test_help_has_no_colour(self):
        with mock.patch.dict(os.environ, {"FORCE_COLOR": "1"}):
            for argv in (["--help"], ["config", "--help"]):
                self.assertNotIn("\x1b", self.run_cli(*argv)[1])

    def test_version(self):
        for argv in (["--version"], ["config", "--version"], ["--version", "config"]):
            with self.subTest(argv=argv):
                self.assertEqual(self.run_cli(*argv), (0, f"gvbt {__version__}\n", ""))

    def test_config_without_file(self):
        code, out, err = self.run_cli("--lang", "es", "config")
        self.assertEqual((code, err), (0, ""))
        self.assertIn(f"Carpeta de gvbt: {self.home}\n", out)
        self.assertIn(f"{self.path} (no existe)\n", out)
        self.assertIn("language = null (por defecto)", out)
        self.assertIn('tester_model = "sonnet" (por defecto)', out)
        self.assertFalse(self.path.exists())

    def test_config_with_file_and_its_language(self):
        self.path.write_text('{"language": "es", "round_sessions": 3}', encoding="utf-8")
        code, out, _ = self.run_cli("config")
        self.assertEqual(code, 0)
        self.assertIn(f"Archivo de configuración: {self.path}\n", out)
        self.assertIn("round_sessions = 3 (del archivo)", out)
        self.assertIn("session_minutes = 30 (por defecto)", out)

    def test_config_as_json_before_and_after_the_command(self):
        self.path.write_text('{"round_sessions": 3}', encoding="utf-8")
        for argv in (["--json", "config"], ["config", "--json"]):
            with self.subTest(argv=argv):
                code, out, err = self.run_cli(*argv)
                self.assertEqual((code, err), (0, ""))
                document = json.loads(out)
                self.assertEqual(document["home"], str(self.home))
                self.assertEqual(document["file"], {"path": str(self.path), "exists": True})
                self.assertEqual(document["settings"]["round_sessions"], {"value": 3, "source": "file"})
                self.assertEqual(document["settings"]["language"], {"value": None, "source": "default"})
                self.assertEqual(len(document["settings"]), 5)

    def test_usage_errors(self):
        cases = [
            (["nope"], "error.unknown_command"),
            (["--bogus"], "error.unrecognized_arguments"),
            (["config", "extra"], "error.unrecognized_arguments"),
            (["config", "--vers"], "error.unrecognized_arguments"),
            (["--lang"], "error.needs_value"),
            (["config", "--lang"], "error.needs_value"),
            (["--version=1"], "error.takes_no_value"),
            (["config", "--help=1"], "error.takes_no_value"),
            (["--lang", "fr", "config"], "error.invalid_language"),
            (["config", "--lang=fr"], "error.invalid_language"),
        ]
        os.environ["GVBT_LANG"] = "es"
        for argv, key in cases:
            with self.subTest(argv=argv):
                code, out, err = self.run_cli("--json", *argv)
                self.assertEqual(code, 2)
                error = json.loads(out)["error"]
                self.assertEqual(error["code"], key)
                self.assertEqual(err, f"gvbt: {error['message']}\n")
                self.assert_no_english(err)
                code, out, again = self.run_cli(*argv)
                self.assertEqual((code, out, again), (2, "", err.replace("--json ", "")))

    def test_an_error_is_one_line(self):
        code, _, err = self.run_cli("--bo\ngus")
        self.assertEqual(code, 2)
        self.assertEqual(err.count("\n"), 1)
        self.assertIn("--bo\\ngus", err)

    def test_config_error(self):
        self.path.write_text('{"round_session": 3}', encoding="utf-8")
        code, out, err = self.run_cli("--lang", "es", "config")
        self.assertEqual((code, out), (1, ""))
        self.assertTrue(err.startswith(f"gvbt: {self.path}: clave desconocida 'round_session'"), err)
        code, out, _ = self.run_cli("config", "--json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["error"]["code"], "error.config_unknown_key")

    def test_a_broken_config_does_not_stop_help_version_or_usage_errors(self):
        self.path.write_text('{"language": "es",', encoding="utf-8")
        code, out, err = self.run_cli("--help")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("usage: gvbt", out)
        self.assertEqual(self.run_cli("--version"), (0, f"gvbt {__version__}\n", ""))
        code, _, err = self.run_cli("--bogus")
        self.assertEqual((code, err), (2, "gvbt: unrecognized arguments: --bogus\n"))
        os.environ["LANG"] = "es_ES.UTF-8"
        code, _, err = self.run_cli("config")
        self.assertEqual(code, 1)
        self.assertIn("no es JSON válido", err)

    def test_ctrl_c(self):
        with mock.patch("gvbt.config.load", side_effect=KeyboardInterrupt):
            self.assertEqual(self.run_cli("config"), (130, "", ""))

    def run_process(self, *argv, **kwargs):
        environ = {"GVBT_HOME": str(self.home), "PYTHONPATH": SOURCES}
        return subprocess.run([sys.executable, "-B", "-m", "gvbt", *argv], env=environ, cwd=self.home,
                              stderr=subprocess.PIPE, text=True, timeout=60, **kwargs)

    def test_as_a_module(self):
        done = self.run_process("--version", stdout=subprocess.PIPE)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, f"gvbt {__version__}\n", ""))

    def test_closed_output_pipe(self):
        for argv in (["config"], ["config", "--json"], ["--help"]):
            with self.subTest(argv=argv):
                read, write = os.pipe()
                os.close(read)
                try:
                    done = self.run_process(*argv, stdout=write)
                finally:
                    os.close(write)
                self.assertEqual(done.stderr, "")
                self.assertIn(done.returncode, (0, 1))


if __name__ == "__main__":
    unittest.main()

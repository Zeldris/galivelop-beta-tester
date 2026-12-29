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
            (["--"], "error.invalid_command_line"),
            (["--", "config", "--lang", "es"], "error.invalid_command_line"),
            (["config", "--"], "error.invalid_command_line"),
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

    def test_separator_with_a_broken_config(self):
        self.path.write_text("{", encoding="utf-8")
        code, out, _ = self.run_cli("--", "config", "--json")
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out)["error"]["code"], "error.invalid_command_line")

    def test_no_home_folder_at_all(self):
        del os.environ["GVBT_HOME"]
        with mock.patch.object(Path, "home", side_effect=RuntimeError):
            self.assertEqual(self.run_cli("--version"), (0, f"gvbt {__version__}\n", ""))
            self.assertEqual(self.run_cli("--help")[0], 0)
            code, out, err = self.run_cli("--json", "config")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["error"]["code"], "error.no_home")
        self.assertIn("set HOME or GVBT_HOME", err)

    def test_without_stderr_the_json_stays_clean(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(sys, "stderr", None):
            code = main(["--json", "nope"])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out.getvalue())["error"]["code"], "error.unknown_command")

    def test_ctrl_c(self):
        with mock.patch("gvbt.config.load", side_effect=KeyboardInterrupt):
            self.assertEqual(self.run_cli("config"), (130, "", ""))

    def run_process(self, *argv, env=None, **kwargs):
        environ = {"GVBT_HOME": str(self.home), "PYTHONPATH": SOURCES, **(env or {})}
        kwargs.setdefault("stderr", subprocess.PIPE)
        return subprocess.run([sys.executable, "-B", "-m", "gvbt", *argv], env=environ, cwd=self.home,
                              text=True, timeout=60, **kwargs)

    def closed_pipe(self):
        """The writing end of a pipe that nobody reads."""
        read, write = os.pipe()
        os.close(read)
        self.addCleanup(os.close, write)
        return write

    def test_as_a_module(self):
        done = self.run_process("--version", stdout=subprocess.PIPE)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, f"gvbt {__version__}\n", ""))

    def test_closed_output_pipe(self):
        for argv in (["config"], ["config", "--json"], ["--help"]):
            with self.subTest(argv=argv):
                done = self.run_process(*argv, stdout=self.closed_pipe())
                self.assertEqual((done.returncode, done.stderr), (1, ""))

    def test_closed_error_pipe(self):
        done = self.run_process("--json", "nope", stdout=subprocess.PIPE, stderr=self.closed_pipe())
        self.assertEqual(done.returncode, 2)
        self.assertEqual(json.loads(done.stdout)["error"]["code"], "error.unknown_command")
        done = self.run_process("nope", stdout=subprocess.PIPE, stderr=self.closed_pipe())
        self.assertEqual((done.returncode, done.stdout), (2, ""))

    @unittest.skipUnless(os.path.exists("/dev/full"), "needs /dev/full")
    def test_full_disk(self):
        with open("/dev/full", "w") as full:
            for argv in (["config"], ["config", "--json"], ["--help"], ["--version"]):
                with self.subTest(argv=argv):
                    done = self.run_process(*argv, stdout=full)
                    self.assertEqual((done.returncode, done.stderr), (1, "gvbt: cannot write the output\n"))
            done = self.run_process("--json", "nope", stdout=full)
            self.assertEqual(done.returncode, 2)
            self.assertRegex(done.stderr, r"^gvbt: unknown command in: .*\n$")

    def test_an_output_that_cannot_encode_accents(self):
        done = self.run_process("--lang", "es", "config", env={"PYTHONIOENCODING": "ascii"}, stdout=subprocess.PIPE)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertIn("Archivo de configuraci\\xf3n: ", done.stdout)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs FIFOs")
    def test_a_fifo_as_config_does_not_block(self):
        os.mkfifo(self.path)
        done = self.run_process("--version", stdout=subprocess.PIPE)
        self.assertEqual((done.returncode, done.stdout), (0, f"gvbt {__version__}\n"))
        done = self.run_process("config", stdout=subprocess.PIPE)
        self.assertEqual((done.returncode, done.stderr), (1, f"gvbt: {self.path} is not a regular file\n"))


if __name__ == "__main__":
    unittest.main()

"""Command line of gvbt.

argparse does not translate its own strings, so every one that can reach a person is replaced here: the usage
prefix (formatter), the headings and the help of `-h` (own groups and option) and the errors (`exit_on_error=False`,
and `error` for those that argparse reports through it anyway).
"""

import argparse
import functools
import json
import os
import shlex
import sys
from collections.abc import Sequence

from gvbt import __version__, config
from gvbt.errors import GvbtError
from gvbt.texts import SUPPORTED, Texts, choose_language

FAILURE = 1
USAGE_ERROR = 2
# What a shell gives to a command that Ctrl-C stops.
INTERRUPTED = 130


class _UsageError(GvbtError):
    """The command line is wrong."""


class _Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs) -> None:
        # Raise ArgumentError, which names the option; subparsers are built with this class too.
        kwargs.setdefault("exit_on_error", False)
        super().__init__(*args, **kwargs)
        # Option name, as ArgumentError gives it -> text key of the only thing that can be wrong with it.
        self.option_problems: dict[str, str] = {}
        # Python 3.14 colours the help.
        self.color = False

    def error(self, message: str) -> None:
        # `message` is in English, so it is never shown.
        raise argparse.ArgumentError(None, message)


class _Formatter(argparse.HelpFormatter):
    def __init__(self, *args, usage_prefix: str, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._usage_prefix = usage_prefix

    def add_usage(self, usage, actions, groups, prefix=None) -> None:
        prefix = self._usage_prefix if prefix is None else prefix
        super().add_usage(usage, actions, groups, prefix)


def _build_parser(texts: Texts) -> tuple[_Parser, dict[str, _Parser]]:
    """The parser of gvbt and those of its commands, by name."""
    settings = {
        "add_help": False,
        "allow_abbrev": False,
        "formatter_class": functools.partial(_Formatter, usage_prefix=texts("cli.usage_prefix")),
    }
    parser = _Parser(prog="gvbt", description=texts("cli.description"), **settings)
    commands = parser.add_subparsers(dest="command", title=texts("cli.commands_heading"))

    def add_options(target: _Parser, **defaults: str) -> None:
        """The options every command takes."""
        options = target.add_argument_group(texts("cli.options_heading"))
        flags = [
            options.add_argument(*names, action="store_true", help=texts(key), **defaults)
            for names, key in (
                (("-h", "--help"), "cli.help_help"),
                (("--version",), "cli.version_help"),
                (("--json",), "cli.json_help"),
            )
        ]
        language = options.add_argument(
            "--lang", metavar="{%s}" % ",".join(SUPPORTED), help=texts("cli.lang_help"), **defaults
        )
        # In the main parser, which is where the errors of a command end up.
        for action in flags:
            parser.option_problems["/".join(action.option_strings)] = "error.takes_no_value"
        parser.option_problems["/".join(language.option_strings)] = "error.needs_value"

    add_options(parser)
    about = texts("cli.config_help")
    command = commands.add_parser("config", help=about, description=about, **settings)
    # Without SUPPRESS, the default of the command would replace what was given before its name.
    add_options(command, default=argparse.SUPPRESS)
    return parser, commands.choices


def _before_separator(argv: Sequence[str]) -> Sequence[str]:
    return argv[: argv.index("--")] if "--" in argv else argv


def _requested_language(argv: Sequence[str]) -> str | None:
    """The value of the last `--lang`, read before parsing so that usage errors are translated too."""
    value = None
    arguments = _before_separator(argv)
    for index, argument in enumerate(arguments):
        if argument.startswith("--lang="):
            value = argument.partition("=")[2]
        elif argument == "--lang" and index + 1 < len(arguments):
            value = arguments[index + 1]
    return value


def _parse(parser: _Parser, commands: dict[str, _Parser], argv: Sequence[str]) -> argparse.Namespace:
    try:
        args, unknown = parser.parse_known_args(argv)
    except argparse.ArgumentError as error:
        name = error.argument_name
        if name in parser.option_problems:
            raise _UsageError(parser.option_problems[name], option=name) from None
        if name == "command":
            raise _UsageError("error.unknown_command", args=shlex.join(argv), choices=", ".join(commands)) from None
        raise _UsageError("error.invalid_command_line", args=shlex.join(argv)) from None
    if args.lang is not None and args.lang not in SUPPORTED:
        raise _UsageError("error.invalid_language", value=repr(args.lang), choices=", ".join(SUPPORTED))
    if unknown:
        raise _UsageError("error.unrecognized_arguments", args=shlex.join(unknown))
    return args


def _show_config(settings: config.Config, texts: Texts, as_json: bool) -> None:
    sources = {name: "file" if name in settings.from_file else "default" for name in settings.values}
    if as_json:
        document = {
            "home": str(settings.home),
            "file": {"path": str(settings.path), "exists": settings.exists},
            "settings": {name: {"value": v, "source": sources[name]} for name, v in settings.values.items()},
        }
        print(json.dumps(document, indent=2, allow_nan=False))
        return
    print(texts("cli.config_home", path=settings.home))
    if settings.exists:
        print(texts("cli.config_file", path=settings.path))
    else:
        print(texts("cli.config_file_absent", path=settings.path))
    named = {"file": texts("cli.source_file"), "default": texts("cli.source_default")}
    for name, value in settings.values.items():
        shown = json.dumps(value, ensure_ascii=False)
        print(texts("cli.setting", name=name, value=shown, source=named[sources[name]]))


def _report(error: GvbtError, texts: Texts, as_json: bool) -> None:
    message = texts(error.key, **error.values)
    # One line, whatever a path or an argument holds.
    message = "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in message)
    print(f"gvbt: {message}", file=sys.stderr)
    if as_json:
        print(json.dumps({"error": {"code": error.key, "message": message}}))


def _run(argv: list[str]) -> int:
    # A broken configuration only stops the commands that need it.
    settings, broken = None, None
    try:
        settings = config.load()
    except GvbtError as error:
        broken = error
    configured = None if settings is None else settings.values["language"]
    texts = Texts(choose_language(_requested_language(argv), configured))
    parser, commands = _build_parser(texts)
    as_json = "--json" in _before_separator(argv)
    try:
        args = _parse(parser, commands, argv)
        if args.help or (args.command is None and not args.version):
            commands.get(args.command, parser).print_help()
        elif args.version:
            print(f"gvbt {__version__}")
        elif broken is not None:
            raise broken
        else:
            _show_config(settings, texts, args.json)
    except GvbtError as error:
        _report(error, texts, as_json)
        return USAGE_ERROR if isinstance(error, _UsageError) else FAILURE
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run gvbt and return its exit code."""
    argv = sys.argv[1:] if argv is None else list(argv)
    # An output that cannot encode an accent gets it escaped instead of a traceback.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        code = _run(argv)
        if sys.stdout is not None:
            sys.stdout.flush()
    except KeyboardInterrupt:
        return INTERRUPTED
    except BrokenPipeError:
        # Nobody is reading: point stdout elsewhere so that the flush at exit does not fail again.
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        os.close(devnull)
        return FAILURE
    return code

"""The command line."""
import argparse
import re
import shutil
import sys
from pathlib import Path

from . import __version__, report
from .blind import blind_sheet
from .engine import NoKey, check
from .errors import Unreadable
from .parse import parse_test
from .reading import load, read_text


def build_parser():
    parser = argparse.ArgumentParser(
        prog="packcheck",
        description="Check an English test and its answer key before sending them.",
        epilog="Exit code: 0 no errors, 1 errors found, 2 the check could not run.")
    parser.add_argument("test", help="test file")
    parser.add_argument("key", nargs="?",
                        help="answer key file (leave out if the test has an ANSWER KEY part)")
    parser.add_argument("--grade", type=int, help="target school grade, 3 to 12")
    parser.add_argument("--allow", metavar="FILE",
                        help="words taught in class: not reported as too hard")
    parser.add_argument("--word-margin", type=int, default=0, choices=(0, 1, 2),
                        help="show words this many levels above the grade as notes, not "
                        "warnings (default 0)")
    parser.add_argument("--no-translations", action="store_true",
                        help="the test is not meant to have Vietnamese translations")
    parser.add_argument("--second-key", metavar="FILE",
                        help="answers from someone who solved the test without the key")
    parser.add_argument("--blind-sheet", action="store_true",
                        help="print the test without key or translations, then stop")
    parser.add_argument("--show-text", action="store_true",
                        help="print the text read from the test, numbered, then stop")
    parser.add_argument("--format", choices=("text", "md", "json"), default="text")
    parser.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    parser.add_argument("--ignore", metavar="CODES", default="",
                        help="comma-separated codes to leave out, for example V002,B003")
    parser.add_argument("--balance-tolerance", type=float, default=0.4, metavar="T",
                        help="how far a letter may be from an even share (default 0.4)")
    parser.add_argument("--width", type=int, help="wrap text output at this many columns")
    parser.add_argument("--version", action="version", version=f"packcheck {__version__}")
    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            # A Windows console may not be UTF-8, and messages quote Vietnamese.
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    names = {"test": Path(args.test).name}
    try:
        test_text, notes = load(args.test)
        if args.show_text:
            for number, line in enumerate(test_text.splitlines(), start=1):
                print(f"{number:4}  {line}")
            return 0
        if args.blind_sheet:
            for note in notes:
                print(f"packcheck: {note.message}", file=sys.stderr)
            print(blind_sheet(parse_test(test_text)), end="")
            return 0
        key_text = second = None
        if args.key:
            (key_text, more), names["key"] = load(args.key), Path(args.key).name
            notes += more
        if args.second_key:
            (second, more), names["second"] = load(args.second_key), Path(args.second_key).name
            notes += more
        allow = ()
        if args.allow:
            allow = [w for w in re.split(r"[,\n]+", read_text(args.allow)) if w.strip()]
            allow = [w.strip() for w in allow]
        result = check(test_text, key_text, grade=args.grade, second_key=second,
                       balance_tolerance=args.balance_tolerance,
                       word_margin=args.word_margin,
                       allow=allow, translations=not args.no_translations,
                       notes=notes,
                       ignore=[c.strip() for c in args.ignore.split(",") if c.strip()])
    except (Unreadable, NoKey) as error:
        print(f"packcheck: {error}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(report.as_json(result, names))
    elif args.format == "md":
        print(report.as_markdown(result, names))
    else:
        width = args.width or min(shutil.get_terminal_size((80, 24)).columns, 100)
        print(report.as_text(result, names, width))
    failed = result.count("error") or (args.strict and result.count("warning"))
    return 1 if failed else 0

"""The command line."""
import argparse
import re
import shutil
import sys
from pathlib import Path

from . import __version__, report
from .engine import NoKey, check
from .reading import Unreadable, read_text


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
    parser.add_argument("--no-translations", action="store_true",
                        help="the test is not meant to have Vietnamese translations")
    parser.add_argument("--second-key", metavar="FILE",
                        help="answers from someone who solved the test without the key")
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
        test_text = read_text(args.test)
        key_text = second = None
        if args.key:
            key_text, names["key"] = read_text(args.key), Path(args.key).name
        if args.second_key:
            second, names["second"] = read_text(args.second_key), Path(args.second_key).name
        allow = ()
        if args.allow:
            allow = [w for w in re.split(r"[,\n]+", read_text(args.allow)) if w.strip()]
            allow = [w.strip() for w in allow]
        result = check(test_text, key_text, grade=args.grade, second_key=second,
                       balance_tolerance=args.balance_tolerance,
                       allow=allow, translations=not args.no_translations,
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

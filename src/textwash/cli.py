"""Command-line interface for textwash."""

from __future__ import annotations

import argparse
import sys

from textwash import __version__
from textwash.cleaner import clean_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="textwash",
        description=(
            "Clean pasted text: remove invisible characters, normalize smart "
            "quotes, dashes and weird spaces. Zero dependencies."
        ),
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="-",
        help="file to clean (default: read from stdin)",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="write the cleaned text to FILE instead of stdout",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="print the report and exit 1 if the text would change, 0 if already clean",
    )
    parser.add_argument(
        "--collapse-spaces",
        action="store_true",
        help="also squeeze repeated spaces inside lines into one",
    )
    parser.add_argument(
        "--keep-blank-lines",
        action="store_true",
        help="keep runs of blank lines as they are",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="do not print the change report",
    )
    parser.add_argument("--version", action="version", version=f"textwash {__version__}")
    return parser


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        raw = _read_input(args.file)
    except OSError as exc:
        print(f"textwash: cannot read {args.file}: {exc.strerror or exc}", file=sys.stderr)
        return 2

    cleaned, report = clean_text(
        raw,
        collapse_spaces=args.collapse_spaces,
        keep_blank_lines=args.keep_blank_lines,
    )

    if not args.quiet:
        if report.total_changes:
            for line in report.summary_lines():
                print(line, file=sys.stderr)
        else:
            print("textwash: text is already clean", file=sys.stderr)

    if args.check:
        return 1 if report.total_changes else 0

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(cleaned)
    else:
        sys.stdout.write(cleaned)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Command line entry point for jsonfmt."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from jsonfmt.core import (
    DEFAULT_BACKUP_SUFFIX,
    DEFAULT_INDENT,
    JsonFormatError,
    load_json,
    render,
    write_with_backup,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jsonfmt",
        description="Pretty-print JSON files and optionally sort their keys.",
    )
    parser.add_argument("paths", nargs="+", type=Path, help="JSON files to format")
    parser.add_argument(
        "--sort", action="store_true", help="sort object keys alphabetically"
    )
    parser.add_argument(
        "--in-place", action="store_true", help="rewrite files and keep a backup"
    )
    parser.add_argument(
        "--check", action="store_true", help="exit 1 when a file is not formatted"
    )
    parser.add_argument(
        "--indent", type=int, default=DEFAULT_INDENT, help="indent width (default: 2)"
    )
    parser.add_argument(
        "--backup-suffix",
        default=DEFAULT_BACKUP_SUFFIX,
        help="suffix used for backup files (default: .bak)",
    )
    return parser


def run(args: argparse.Namespace) -> int:
    status = 0
    for path in args.paths:
        try:
            original = path.read_text(encoding="utf-8")
            data = load_json(path)
            text = render(data, indent=args.indent, sort_keys=args.sort)
        except (OSError, JsonFormatError) as exc:
            print(f"jsonfmt: {exc}", file=sys.stderr)
            status = 1
            continue

        if args.check:
            if original != text:
                print(f"jsonfmt: {path} is not formatted", file=sys.stderr)
                status = 1
            continue

        if args.in_place:
            try:
                write_with_backup(path, text, args.backup_suffix)
            except JsonFormatError as exc:
                print(f"jsonfmt: {exc}", file=sys.stderr)
                status = 1
            continue

        sys.stdout.write(text)
    return status


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.in_place and args.check:
        parser.error("--in-place and --check cannot be combined")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())

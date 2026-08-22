"""Command-line entry point for codebase-report."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="codebase-report",
        description=(
            "Scan a codebase with the Cursor SDK and write a detailed "
            "Markdown or PDF report."
        ),
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Directory to scan (default: current working directory)",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        metavar="FILE",
        help="Filename/path where the report will be written (required)",
    )
    parser.add_argument(
        "--pdf",
        action="store_true",
        help="Write a PDF report instead of Markdown",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    scan_path = Path(args.path)
    if not scan_path.exists():
        print(f"error: path does not exist: {scan_path}", file=sys.stderr)
        return 1
    if not scan_path.is_dir():
        print(f"error: path is not a directory: {scan_path}", file=sys.stderr)
        return 1

    output_path = Path(args.output)

    from codebase_report.export import write_markdown, write_pdf
    from codebase_report.scanner import ScanError, scan_codebase

    try:
        report = scan_codebase(scan_path)
        if args.pdf:
            write_pdf(report, output_path)
        else:
            write_markdown(report, output_path)
    except ScanError as err:
        print(f"error: {err}", file=sys.stderr)
        return err.exit_code
    except OSError as err:
        print(f"error: failed to write {output_path}: {err}", file=sys.stderr)
        return 1
    except RuntimeError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    print(f"Wrote report to {output_path.resolve()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Command line entry point."""

import argparse
from pathlib import Path
import sys

from . import __version__
from .core import ConsolidationError, consolidate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Consolidate matching tabular XLSX reports by department."
    )
    parser.add_argument("input_dir", type=Path, help="Directory of source XLSX files")
    parser.add_argument("output", type=Path, help="Output XLSX workbook")
    parser.add_argument("--sheet", help="Use a named worksheet instead of the active worksheet")
    parser.add_argument("--header-row", type=int, default=1, help="1-based header row (default: 1)")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing output")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)

    try:
        result = consolidate(args.input_dir, args.output, sheet=args.sheet,
                             header_row=args.header_row, overwrite=args.overwrite)
    except (ConsolidationError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK: {result.files} files | {result.areas} areas | {result.rows} rows")
    print(f"Output: {result.output}")
    return 0

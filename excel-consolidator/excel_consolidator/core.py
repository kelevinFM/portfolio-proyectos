"""Consolidate trusted, tabular XLSX files without mutating source files."""

from __future__ import annotations

from collections import Counter
from copy import copy
from dataclasses import dataclass
from pathlib import Path
import os
import re
from tempfile import NamedTemporaryFile
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.utils.exceptions import InvalidFileException
from zipfile import BadZipFile


class ConsolidationError(ValueError):
    """Input does not meet the consolidation contract."""


PROVENANCE = ("Area", "Source file", "Source row")
INVALID_SHEET_TITLE = re.compile(r"[\\/*?:\[\]]")
MAX_ROWS = 1_048_576
MAX_COLS = 16_384


@dataclass(frozen=True)
class CellSnapshot:
    value: Any
    font: Any
    fill: Any
    border: Any
    alignment: Any
    number_format: str
    data_type: str


@dataclass
class SourceRow:
    row_number: int
    cells: list[CellSnapshot]
    height: float | None


@dataclass
class Source:
    path: Path
    area: str
    sheet_name: str
    headers: tuple[str, ...]
    header_cells: list[CellSnapshot]
    header_height: float | None
    rows: list[SourceRow]
    widths: list[float]


@dataclass(frozen=True)
class Result:
    files: int
    rows: int
    areas: int
    output: Path


def is_blank(value: Any) -> bool:
    return value is None or isinstance(value, str) and not value.strip()


def snapshot(cell) -> CellSnapshot:
    return CellSnapshot(cell.value, copy(cell.font), copy(cell.fill),
                        copy(cell.border), copy(cell.alignment),
                        cell.number_format, cell.data_type)


def write_snapshot(cell, item: CellSnapshot) -> None:
    cell.value = item.value
    # Preserve literal text beginning with '=' instead of turning it into a formula.
    if item.data_type in {"s", "inlineStr", "str"}:
        cell.data_type = "s"
    cell.font = copy(item.font)
    cell.fill = copy(item.fill)
    cell.border = copy(item.border)
    cell.alignment = copy(item.alignment)
    cell.number_format = item.number_format


def write_literal(cell, value: Any) -> None:
    cell.value = value
    if isinstance(value, str):
        cell.data_type = "s"


def area_name(path: Path) -> str:
    # Files such as "Compras__2026-01.xlsx" belong to area "Compras".
    area = path.stem.split("__", 1)[0].strip()
    if not area:
        raise ConsolidationError(f"{path.name}: empty department name")
    return area


def load_source(path: Path, sheet: str | None, header_row: int) -> Source:
    try:
        wb = load_workbook(path, read_only=False, data_only=False, keep_links=False)
    except (InvalidFileException, BadZipFile, OSError, ValueError, KeyError) as exc:
        raise ConsolidationError(f"{path.name}: invalid or unreadable XLSX ({exc})") from exc
    try:
        if sheet is not None and sheet not in wb.sheetnames:
            raise ConsolidationError(f"{path.name}: worksheet {sheet!r} not found")
        ws = wb[sheet] if sheet is not None else wb.active
        if ws is None:
            raise ConsolidationError(f"{path.name}: no active worksheet")
        header = list(ws[header_row])
        populated = [i for i, c in enumerate(header, 1) if not is_blank(c.value)]
        if not populated:
            raise ConsolidationError(f"{path.name}: row {header_row} does not contain headers")
        ncols = populated[-1]
        if ncols + len(PROVENANCE) > MAX_COLS:
            raise ConsolidationError(f"{path.name}: too many columns")
        cells = header[:ncols]
        if any(c.data_type == "f" or not isinstance(c.value, str) or not c.value.strip()
               for c in cells):
            raise ConsolidationError(f"{path.name}: headers must be contiguous, non-empty text")
        headers = tuple(c.value.strip() for c in cells)
        normalized = tuple(h.casefold() for h in headers)
        if len(set(normalized)) != len(headers):
            raise ConsolidationError(f"{path.name}: duplicate header names")
        if set(normalized) & {name.casefold() for name in PROVENANCE}:
            raise ConsolidationError(f"{path.name}: header conflicts with provenance columns")
        if any(m.max_row >= header_row for m in ws.merged_cells.ranges):
            raise ConsolidationError(f"{path.name}: merged cells within tabular data are unsupported")
        rows = []
        for row in ws.iter_rows(min_row=header_row + 1):
            if any(not is_blank(c.value) for c in row[ncols:]):
                raise ConsolidationError(
                    f"{path.name}: data outside header columns in source row {row[0].row}"
                )
            record = row[:ncols]
            if all(is_blank(c.value) for c in record):
                continue
            if any(c.data_type in {"f", "e"} for c in record):
                raise ConsolidationError(
                    f"{path.name}: formula or Excel error in row {row[0].row}; "
                    "export calculated values before consolidation"
                )
            row_num = record[0].row
            rows.append(SourceRow(row_num, [snapshot(c) for c in record],
                                  ws.row_dimensions[row_num].height))
        widths = []
        for i in range(1, ncols + 1):
            widths.append(max(12, min(80, ws.column_dimensions[get_column_letter(i)].width or 13)))
        return Source(path, area_name(path), ws.title, headers, [snapshot(c) for c in cells],
                      ws.row_dimensions[header_row].height, rows, widths)
    finally:
        wb.close()


def unique_title(area: str, used: set[str]) -> str:
    base = INVALID_SHEET_TITLE.sub("_", area).strip().strip("'") or "Area"
    base = base[:31]
    candidate = base
    suffix = 2
    while candidate.casefold() in used:
        tag = f" ({suffix})"
        candidate = base[:31 - len(tag)] + tag
        suffix += 1
    used.add(candidate.casefold())
    return candidate


def decorate_header(cell) -> None:
    cell.font = Font(name="Calibri", bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="234C67")
    cell.alignment = Alignment(vertical="center", wrap_text=True)


def build_table(ws, sources: list[Source]) -> None:
    first = sources[0]
    for col, title in enumerate(PROVENANCE, 1):
        cell = ws.cell(1, col)
        write_literal(cell, title)
        decorate_header(cell)
    for col, item in enumerate(first.header_cells, 4):
        cell = ws.cell(1, col)
        write_snapshot(cell, item)
        write_literal(cell, first.headers[col - 4])
    ws.row_dimensions[1].height = max(25, first.header_height or 15)
    widths = [20, 36, 15] + [max(s.widths[i] for s in sources)
                              for i in range(len(first.headers))]
    for col, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width
    out_row = 2
    for source in sources:
        for row in source.rows:
            for col, val in enumerate((source.area, source.path.name, row.row_number), 1):
                write_literal(ws.cell(out_row, col), val)
            for col, item in enumerate(row.cells, 4):
                write_snapshot(ws.cell(out_row, col), item)
            if row.height:
                ws.row_dimensions[out_row].height = row.height
            out_row += 1
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(first.headers)+3)}{max(1,ws.max_row)}"


def build_summary(ws, sources: list[Source], area_sheets: dict[str, str]) -> None:
    ws.append(["Area", "Source file", "Source worksheet", "Rows", "Output worksheet"])
    for cell in ws[1]:
        decorate_header(cell)
    for source in sources:
        row = ws.max_row + 1
        for col, value in enumerate((source.area, source.path.name, source.sheet_name,
                                     len(source.rows), area_sheets[source.area]), 1):
            write_literal(ws.cell(row, col), value)
    summary_row = ws.max_row + 1
    write_literal(ws.cell(summary_row, 1), "TOTAL")
    write_literal(ws.cell(summary_row, 2), f"{len(sources)} files")
    write_literal(ws.cell(summary_row, 3), f"{len(area_sheets)} areas")
    write_literal(ws.cell(summary_row, 4), sum(len(s.rows) for s in sources))
    for cell in ws[summary_row]:
        cell.font = Font(name="Calibri", bold=True, color="234C67")
        cell.fill = PatternFill("solid", fgColor="E3EDF1")
    for col, width in enumerate((24, 38, 24, 12, 30), 1):
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.row_dimensions[1].height = 25
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:E{summary_row-1}"


def consolidate(input_dir: Path, output: Path, *, sheet: str | None = None,
                header_row: int = 1, overwrite: bool = False) -> Result:
    input_dir = Path(input_dir)
    output = Path(output)
    if not input_dir.is_dir():
        raise ConsolidationError(f"Input directory does not exist: {input_dir}")
    if output.suffix.lower() != ".xlsx":
        raise ConsolidationError("Output filename must end with .xlsx")
    if output.resolve().parent == input_dir.resolve():
        raise ConsolidationError("Keep the output outside the input directory to protect source files")
    if not 1 <= header_row <= MAX_ROWS:
        raise ConsolidationError("Header row is outside the Excel row limit")
    if output.exists() and not overwrite:
        raise ConsolidationError(f"Output exists: {output}. Use --overwrite to replace it.")
    paths = sorted(
        (p for p in input_dir.iterdir()
         if p.is_file() and p.suffix.lower() == ".xlsx" and not p.name.startswith("~$")
         and p.resolve() != output.resolve()),
        key=lambda p: (p.name.casefold(), p.name),
    )
    if not paths:
        raise ConsolidationError("No input .xlsx files found")
    sources = [load_source(p, sheet, header_row) for p in paths]
    expected = sources[0].headers
    for source in sources[1:]:
        if source.headers != expected:
            raise ConsolidationError(
                f"{source.path.name}: header schema mismatch; expected {expected!r}, "
                f"received {source.headers!r}"
            )
    area_counts = Counter()
    for source in sources:
        area_counts[source.area] += len(source.rows)
    total = sum(area_counts.values())
    if total > MAX_ROWS - 1 or len(sources) > MAX_ROWS - 2:
        raise ConsolidationError("Consolidated dataset exceeds the Excel row limit")
    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"
    combined = wb.create_sheet("Consolidated")
    used = {"summary", "consolidated"}
    area_sheets = {}
    for area in sorted(area_counts, key=lambda name: (name.casefold(), name)):
        title = unique_title(area, used)
        area_sheets[area] = title
        build_table(wb.create_sheet(title), [s for s in sources if s.area == area])
    build_table(combined, sources)
    build_summary(summary, sources, area_sheets)
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with NamedTemporaryFile(prefix=".consolidated-", suffix=".xlsx", dir=output.parent,
                                delete=False) as handle:
            temp = Path(handle.name)
        wb.save(temp)
        # Avoid overwriting another process's just-created output unless authorized.
        if overwrite:
            os.replace(temp, output)
        else:
            os.link(temp, output)
        return Result(len(sources), total, len(area_sheets), output)
    except FileExistsError as exc:
        raise ConsolidationError(f"Output already exists: {output}") from exc
    finally:
        wb.close()
        if temp is not None:
            temp.unlink(missing_ok=True)

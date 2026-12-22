# Excel Consolidator | Departmental reporting automation

**Original portfolio demo.** This Python command-line application combines matching tabular XLSX files into a traceable workbook and retains essential formatting. All supplied data is synthetic. It is not a live, client-deployed system.

[Documentación en español](README.md) · [Synthetic inputs](examples/input/) · [Example output](examples/output/consolidated.xlsx)

## Features

- Combines department reports into an overall worksheet and separate department worksheets.
- Provides a per-file summary with record counts and source sheet names.
- Adds area, source filename and original row number to each record.
- Preserves values, datetimes, number formats, fonts, fills, borders, alignment, relevant row heights and useful column widths.
- Validates the complete input before export; avoids accidental overwrite and protects source files.

The four synthetic input files contain eight records across three departments: Compras (4), Operaciones (2) and Ventas (2). Output contains five sheets: Summary, Consolidated and one per area. Counts are calculated by Python during export.

## Usage

Requires Python 3.10+, openpyxl 3.1 and a local filesystem supporting hard links (typical Linux/macOS; NTFS on Windows).

```bash
python -m venv .venv
# Activate the environment for your operating system
python -m pip install .
python examples/generate_demo.py
python -m excel_consolidator examples/input examples/output/consolidated.xlsx --sheet Registro --overwrite
```

Alternatively, use the installed excel-consolidate script.

Expected and verified demo result:

```text
OK: 4 files | 3 areas | 8 rows
Output: examples/output/consolidated.xlsx
```

## Input contract

- Trusted local XLSX files in one directory, with the output in a different directory.
- Filenames follow Department__Period.xlsx; otherwise the entire stem is the department.
- The same ordered, non-empty, unique text headers are expected in all source workbooks.
- Defaults to the active worksheet and row 1. Select another sheet and header with --sheet and --header-row.
- Empty rows and Excel temporary files are skipped. Zero values and duplicate records are retained.
- Existing output is never overwritten unless --overwrite is supplied; writing into the source directory is refused.

## Tests

```bash
python -m unittest discover -s tests -v
```

These tests call the real CLI and inspect the produced workbook. They cover consolidation, provenance, styles, counts, empty rows, schema validation, formulas, protection of sources and existing outputs, sheet/header selection, collisions and empty directories.

## Limitations

Designed for trusted rectangular XLSX data. It does not preserve charts, images, pivot tables, hyperlinks, macros, conditional formatting, validation, merged cells or complete pixel-identical layout. Formula and Excel error cells are rejected to avoid corrupting references or values; export formulas as calculated values first. It does not recalculate, deduplicate or aggregate unlike financial measures. Header styling is taken from the first report in each output table. The program uses memory proportional to input data, so large workloads need further scale testing. Microsoft Excel desktop and LibreOffice have not been independently verified; saved workbooks are reopened and checked using openpyxl.

This is illustrative software, not a promise of revenue or savings. It does not use external services, private data, client credentials or genuine client records.

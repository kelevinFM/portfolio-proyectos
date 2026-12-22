from __future__ import annotations

from datetime import datetime
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]


def make_book(path: Path, headers=("Date", "Amount", "Note"),
              records=((datetime(2026, 1, 3), 19.5, "synthetic"),),
              sheet_name="Data", header_row=1) -> None:
    book = Workbook()
    ws = book.active
    ws.title = sheet_name
    for col, value in enumerate(headers, 1):
        ws.cell(header_row, col, value)
    ws.row_dimensions[header_row].height = 22
    for n, values in enumerate(records, header_row+1):
        for col, value in enumerate(values, 1):
            ws.cell(n, col, value)
        ws.cell(n, 1).number_format = "dd/mm/yyyy"
        ws.cell(n, 2).number_format = '"$"#,##0.00'
        ws.cell(n, 2).font = Font(bold=True, color="112233")
        ws.cell(n, 2).fill = PatternFill("solid", fgColor="AABBCC")
        ws.row_dimensions[n].height = 19
    book.save(path)
    book.close()


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.input = Path(self.temp.name) / "reports"
        self.input.mkdir()
        self.output = Path(self.temp.name) / "out" / "report.xlsx"

    def cli(self, *args):
        return run([sys.executable, "-m", "excel_consolidator",
                    str(self.input), str(self.output), *args],
                   cwd=ROOT, capture_output=True, text=True)

    def test_success_provenance_format_and_summary(self):
        a = self.input / "Sales__Jan.xlsx"
        make_book(a, records=((datetime(2026, 1, 3), 19.5, "synthetic"),
                               (None, None, None),
                               (datetime(2026, 1, 5), 0, "zero preserved")))
        make_book(self.input / "Sales__Feb.xlsx")
        make_book(self.input / "Ops__Jan.xlsx")
        make_book(self.input / "~$temporary.xlsx", records=())
        original = a.read_bytes()
        result = self.cli("--sheet", "Data")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 files | 2 areas | 4 rows", result.stdout)
        self.assertEqual(a.read_bytes(), original)
        wb = load_workbook(self.output)
        self.addCleanup(wb.close)
        self.assertEqual(wb.sheetnames, ["Summary", "Consolidated", "Ops", "Sales"])
        summary = wb["Summary"]
        self.assertEqual(summary["D5"].value, 4)
        sales = wb["Sales"]
        self.assertEqual(sales.max_row, 4)
        self.assertEqual(sales["B3"].value, "Sales__Jan.xlsx")
        self.assertEqual(sales["C4"].value, 4)
        self.assertEqual(sales["E4"].value, 0)
        self.assertEqual(sales["E3"].number_format, '"$"#,##0.00')
        self.assertTrue(sales["E3"].font.bold)
        self.assertEqual(sales["E3"].fill.fgColor.rgb, "00AABBCC")
        self.assertEqual(sales.row_dimensions[3].height, 19)
        self.assertEqual(sales.freeze_panes, "D2")
        self.assertEqual(sales.auto_filter.ref, "A1:F4")

    def test_no_overwrite_without_authorization(self):
        make_book(self.input / "Sales.xlsx")
        self.assertEqual(self.cli().returncode, 0)
        data = self.output.read_bytes()
        failure = self.cli()
        self.assertEqual(failure.returncode, 1)
        self.assertIn("Output exists", failure.stderr)
        self.assertEqual(self.output.read_bytes(), data)
        self.assertEqual(self.cli("--overwrite").returncode, 0)

    def test_mismatched_schema_does_not_create_output(self):
        make_book(self.input / "A.xlsx")
        make_book(self.input / "B.xlsx", headers=("Date", "Price", "Note"))
        failure = self.cli()
        self.assertEqual(failure.returncode, 1)
        self.assertIn("schema mismatch", failure.stderr)
        self.assertFalse(self.output.exists())

    def test_formula_rejected(self):
        make_book(self.input / "A.xlsx", records=((datetime(2026, 1, 3), "=1+2", "note"),))
        failure = self.cli()
        self.assertEqual(failure.returncode, 1)
        self.assertIn("formula or Excel error", failure.stderr)
        self.assertFalse(self.output.exists())

    def test_header_row_and_sheet_option(self):
        make_book(self.input / "A.xlsx", sheet_name="Report", header_row=3)
        self.assertEqual(self.cli("--sheet", "Report", "--header-row", "3").returncode, 0)
        wb = load_workbook(self.output)
        self.addCleanup(wb.close)
        self.assertEqual(wb["A"]["C2"].value, 4)
        self.assertEqual(self.cli("--sheet", "Missing", "--overwrite").returncode, 1)

    def test_invalid_sheet_name_collision(self):
        make_book(self.input / "Summary.xlsx")
        make_book(self.input / "Summary (2).xlsx")
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        wb = load_workbook(self.output)
        self.addCleanup(wb.close)
        self.assertEqual(len(set(name.casefold() for name in wb.sheetnames)), 4)
        self.assertEqual(wb["Consolidated"].max_row, 3)

    def test_data_beyond_header_fails(self):
        make_book(self.input / "A.xlsx",
                  records=((datetime(2026, 1, 3), 19, "note", "extra"),))
        failure = self.cli()
        self.assertEqual(failure.returncode, 1)
        self.assertIn("outside header columns", failure.stderr)

    def test_source_files_cannot_be_overwritten(self):
        source = self.input / "Sales.xlsx"
        make_book(source)
        original = source.read_bytes()
        self.output = source
        failure = self.cli("--overwrite")
        self.assertEqual(failure.returncode, 1)
        self.assertIn("protect source files", failure.stderr)
        self.assertEqual(source.read_bytes(), original)

    def test_empty_directory_fails(self):
        failure = self.cli()
        self.assertEqual(failure.returncode, 1)
        self.assertIn("No input", failure.stderr)


if __name__ == "__main__":
    unittest.main()

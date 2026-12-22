"""Generate clearly synthetic office reports; no external data is used."""

from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = Path(__file__).resolve().parent
HEADERS = ("Fecha", "Folio", "Concepto", "Importe MXN", "Estado")
DATA = {
    "Compras__enero.xlsx": [
        (date(2026, 1, 5), "C-001", "Insumos de oficina", 1250, "Pagado"),
        (date(2026, 1, 9), "C-002", "Material de archivo", 840.50, "Pendiente"),
    ],
    "Compras__febrero.xlsx": [
        (date(2026, 2, 3), "C-003", "Papelería", 440, "Pagado"),
        (date(2026, 2, 15), "C-004", "Mantenimiento", 2100, "Pendiente"),
    ],
    "Operaciones__enero.xlsx": [
        (date(2026, 1, 8), "O-001", "Transporte", 900, "Pagado"),
        (date(2026, 1, 22), "O-002", "Material de embalaje", 725.25, "Pendiente"),
    ],
    "Ventas__enero.xlsx": [
        (date(2026, 1, 13), "V-001", "Servicio ficticio A", 6400, "Cobrado"),
        (date(2026, 1, 24), "V-002", "Servicio ficticio B", 3150, "Pendiente"),
    ],
}


def main() -> None:
    root = ROOT / "input"
    root.mkdir(parents=True, exist_ok=True)
    dark = "234C67"
    for filename, data in DATA.items():
        wb = Workbook()
        ws = wb.active
        ws.title = "Registro"
        ws.append(HEADERS)
        for row in data:
            ws.append(row)
        for cell in ws[1]:
            cell.font = Font(name="Calibri", bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor=dark)
            cell.alignment = Alignment(vertical="center")
        ws.row_dimensions[1].height = 25
        for idx, width in enumerate((16, 14, 32, 18, 18), 1):
            ws.column_dimensions[chr(64+idx)].width = width
        for row in ws.iter_rows(min_row=2):
            row[0].number_format = "dd/mm/yyyy"
            row[3].number_format = '"$"#,##0.00'
            row[4].fill = PatternFill("solid", fgColor=
                "FFF2CD" if row[4].value == "Pendiente" else "DCEEDD")
            for cell in row:
                cell.border = Border(bottom=Side(style="thin", color="DDE5EA"))
                cell.alignment = Alignment(vertical="center")
        ws.freeze_panes = "A2"
        wb.save(root / filename)
        wb.close()
    print(f"Generated {len(DATA)} synthetic source files in {root}")


if __name__ == "__main__":
    main()

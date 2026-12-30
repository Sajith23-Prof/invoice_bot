"""Report writer: creates the Excel file for the finance team."""
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from bot import config, database

STATUSES = ["Processed", "Needs review", "Rejected", "Failed"]
COLORS = {"Processed": "D9EAD3", "Needs review": "FFF2CC", "Rejected": "E7E6E6", "Failed": "F4CCCC"}


def safe(value):
    """Stop text from a PDF being run by Excel as a formula."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def fill_sheet(sheet, headers, rows):
    sheet.append(headers)
    for row in rows:
        sheet.append([safe(value) for value in row])
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1E3A5F")
    sheet.freeze_panes = "A2"
    for number, column in enumerate(sheet.columns, start=1):
        width = max(len(str(cell.value or "")) for cell in column)
        sheet.column_dimensions[get_column_letter(number)].width = min(width + 3, 90)


def create_report():
    results = database.get_results()
    counts = Counter(row["status"] for row in results)

    book = Workbook()
    summary = book.active
    summary.title = "Summary"
    fill_sheet(summary, ["Status", "Invoices"],
               [[s, counts[s]] for s in STATUSES] + [["Total", len(results)]])

    rows = []
    for row in results:
        data = json.loads(row["data"]) if row["data"] else {}
        money = [float(data[k]) if k in data else None for k in ("amount", "vat", "total")]
        rows.append([row["filename"], row["status"], row["reason"], data.get("supplier"),
                     row["trn"], row["invoice_no"], data.get("po_number"),
                     data.get("invoice_date"), *money, row["updated_at"]])
    sheet = book.create_sheet("Invoices")
    fill_sheet(sheet, ["File", "Status", "Reason", "Supplier", "TRN", "Invoice number",
                       "PO number", "Invoice date", "Amount (AED)", "VAT (AED)",
                       "Total (AED)", "Updated"], rows)
    for line in sheet.iter_rows(min_row=2):
        line[1].fill = PatternFill("solid", fgColor=COLORS[line[1].value])
        for cell in line[8:11]:
            cell.number_format = "#,##0.00"

    fill_sheet(book.create_sheet("Audit log"), ["Time", "File", "Status", "Reason"],
               [list(row.values()) for row in database.get_audit_log()])

    Path(config.REPORT_FOLDER).mkdir(parents=True, exist_ok=True)
    path = f"{config.REPORT_FOLDER}/report_{datetime.now():%Y%m%d_%H%M%S}.xlsx"
    book.save(path)
    return path, counts

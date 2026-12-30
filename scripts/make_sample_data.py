"""Creates 20 fake invoices, the purchase orders and the answer sheet."""
import json
from decimal import Decimal
from pathlib import Path

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# Two suppliers' ways of writing the same labels
STYLE_A = {"invoice_no": "Invoice No", "trn": "TRN", "date": "Invoice Date", "po_number": "PO Number",
           "amount": "Amount before VAT", "vat": "VAT", "total": "Total"}
STYLE_B = {"invoice_no": "Bill Ref", "date": "Issued On", "trn": "Tax Registration Number",
           "po_number": "Your Order", "amount": "Net", "vat": "Value Added Tax", "total": "Amount Due"}

DESERT = ("Desert Office Supplies", "100000000000001", STYLE_A)
PALM = ("Palm Logistics", "100000000000002", STYLE_B)
MARINA = ("Marina Cleaning", "100000000000003", STYLE_A)

# number, supplier, day, amount, vat, total, approved PO amount, expected result
CASES = [
    (101, DESERT, 5, "1000.00", "50.00", "1050.00", 1000, "Processed"),
    (102, PALM, 6, "2000.00", "100.00", "2100.00", 2000, "Processed"),
    (103, MARINA, 7, "500.00", "25.00", "600.00", 500, "Needs review"),       # wrong total
    (104, DESERT, 8, "3000.00", "100.00", "3100.00", 3000, "Needs review"),   # wrong VAT
    (105, PALM, 9, "12000.00", "600.00", "12600.00", 10000, "Needs review"),  # above PO
    (106, DESERT, 10, "750.50", "37.53", "788.03", 800, "Processed"),
    (107, PALM, 10, "4200.00", "210.00", "4410.00", 4200, "Processed"),
    (108, MARINA, 11, "980.00", "49.00", "1029.00", 1000, "Processed"),
    (109, DESERT, 11, "15250.75", "762.54", "16013.29", 16000, "Processed"),
    (110, PALM, 12, "640.00", "32.00", "672.00", None, "Needs review"),       # unknown PO
    (111, MARINA, 13, "1200.00", "60.00", "1260.00", 1200, "Processed"),
    (112, DESERT, 14, "89.99", "4.50", "94.49", 100, "Processed"),
    (113, PALM, 14, "7300.00", "365.00", "7665.00", 7300, "Processed"),
    (114, MARINA, 15, "450.00", "22.50", "472.50", 450, "Processed"),
    (115, DESERT, 16, "2600.00", "130.00", "2730.00", 2500, "Needs review"),  # above PO
    (116, PALM, 17, "3150.00", "157.50", "3307.50", 3150, "Processed"),
    (117, MARINA, 18, "825.00", "41.25", "866.25", 900, "Processed"),
    (118, DESERT, 19, "5400.00", "0.00", "5400.00", 5400, "Needs review"),    # VAT missing
    (119, PALM, 20, "1999.00", "99.95", "2098.95", 2000, "Processed"),
]


def make_pdf(filename, supplier, style, printed):
    # invariant=1 creates exactly the same file every time
    pdf = canvas.Canvas(f"data/invoices/{filename}", pagesize=A4, invariant=1)
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 780, supplier)
    pdf.setFont("Helvetica", 12)
    y = 740
    for key, label in style.items():
        pdf.drawString(50, y, f"{label}: {printed[key]}")
        y -= 25
    pdf.drawString(50, y - 20, "SAMPLE INVOICE - NOT REAL")
    pdf.save()


def main():
    Path("data/invoices").mkdir(parents=True, exist_ok=True)
    answers, orders = {}, []
    for number, (supplier, trn, style), day, amount, vat, total, approved, result in CASES:
        fields = {"supplier": supplier, "trn": trn, "invoice_no": f"INV-{number}",
                  "po_number": f"PO-{number + 1900}", "invoice_date": f"2026-12-{day:02d}",
                  "amount": amount, "vat": vat, "total": total}
        printed = dict(fields, date=fields["invoice_date"] if style is STYLE_B else f"{day} December 2026")
        for key in ("amount", "vat", "total"):
            printed[key] = f"{Decimal(fields[key]):,.2f}"

        filename = f"invoice_{number}.pdf"
        make_pdf(filename, supplier, style, printed)
        answers[filename] = {"fields": fields, "result": result}
        if number == 101:  # the same invoice sent twice
            make_pdf("invoice_101_copy.pdf", supplier, style, printed)
            answers["invoice_101_copy.pdf"] = {"fields": fields, "result": "Needs review"}
        if approved is not None:
            orders.append({"po_number": fields["po_number"], "trn": trn, "approved_amount": approved})

    pd.DataFrame(orders).to_excel("data/purchase_orders.xlsx", index=False)
    Path("data/answer_sheet.json").write_text(json.dumps(answers, indent=2), encoding="utf-8")
    print(f"Created {len(answers)} PDFs, {len(orders)} purchase orders and the answer sheet")


if __name__ == "__main__":
    main()

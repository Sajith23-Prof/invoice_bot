import pandas as pd

df = pd.read_excel("data/sample_invoices.xlsx")
statuses = []

for row in df.itertuples():
    expected_vat = round(row.amount * 0.05, 2)
    expected_total = round(row.amount + expected_vat, 2)

    if row.vat == expected_vat and row.total == expected_total:
        status = "OK"
    else:
        status = "Needs review"

    statuses.append(status)
    print(row.invoice_no, status)

df["status"] = statuses
df.to_excel("output/reports/practice_report.xlsx", index=False)
import pandas as pd

invoices = [
    {"invoice_no": "INV-001", "supplier": "Desert Office Supplies", "amount": 1000, "vat": 50, "total": 1050},
    {"invoice_no": "INV-002", "supplier": "Palm Logistics", "amount": 2000, "vat": 100, "total": 2100},
    {"invoice_no": "INV-003", "supplier": "Marina Cleaning", "amount": 500, "vat": 25, "total": 600},
]

df = pd.DataFrame(invoices)
df.to_excel("data/sample_invoices.xlsx", index=False)
print("Excel file created")
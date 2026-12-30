"""Auditor: plain Python rules. Returns the problems found; an empty list means OK."""
from decimal import ROUND_HALF_UP, Decimal

import pandas as pd

from bot import config

CENT = Decimal("0.01")


def load_orders(path=config.ORDERS_FILE):
    table = pd.read_excel(path, dtype=str)
    return {
        row.po_number: {"trn": row.trn, "approved_amount": Decimal(row.approved_amount)}
        for row in table.itertuples()
    }


def validate(invoice, orders, is_duplicate):
    problems = []

    if not (invoice.trn.isdigit() and len(invoice.trn) == 15):
        problems.append("TRN must have 15 digits")

    if invoice.amount <= 0:
        problems.append("Amount must be more than zero")

    expected_vat = (invoice.amount * config.VAT_RATE).quantize(CENT, ROUND_HALF_UP)
    if invoice.vat != expected_vat:
        problems.append(f"VAT is AED {invoice.vat}, but 5% is AED {expected_vat}")

    expected_total = invoice.amount + invoice.vat
    if invoice.total != expected_total:
        problems.append(f"Total is AED {invoice.total}, but amount + VAT is AED {expected_total}")

    order = orders.get(invoice.po_number)
    if order is None:
        problems.append(f"{invoice.po_number} is not an approved purchase order")
    else:
        if order["trn"] != invoice.trn:
            problems.append(f"{invoice.po_number} belongs to a different supplier")
        extra = invoice.amount - order["approved_amount"]
        if extra > 0:
            problems.append(f"Amount is AED {extra} above {invoice.po_number}")

    if is_duplicate:
        problems.append("Duplicate: this supplier's invoice number was already received")

    return problems

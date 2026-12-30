import json
from datetime import date
from decimal import Decimal

import pytest

from bot import config, database
from bot.extractor import ExtractionError, Invoice, parse_fields
from bot.validator import validate

TRN = "100000000000001"
ORDERS = {"PO-1": {"trn": TRN, "approved_amount": Decimal("1000")}}
TEXT = f"Desert\nInvoice No: INV-1\nTRN: {TRN}\nPO-1\n1,000.00\n50.00\n1,050.00"


def make_invoice(**changes):
    fields = {"supplier": "Desert", "trn": TRN, "invoice_no": "INV-1", "po_number": "PO-1",
              "invoice_date": date(2026, 12, 1), "amount": "1000.00", "vat": "50.00", "total": "1050.00"}
    return Invoice(**{**fields, **changes})


def test_good_invoice_has_no_problems():
    assert validate(make_invoice(), ORDERS, False) == []


@pytest.mark.parametrize("changes, word", [
    ({"total": "1100.00"}, "Total is"),
    ({"vat": "10.00", "total": "1010.00"}, "VAT is"),
    ({"trn": "123"}, "15 digits"),
    ({"po_number": "PO-9"}, "not an approved"),
    ({"amount": "1200", "vat": "60", "total": "1260"}, "above PO-1"),
    ({"trn": "100000000000002"}, "different supplier"),
    ({"amount": "0", "vat": "0", "total": "0"}, "more than zero"),
])
def test_bad_invoices_are_caught(changes, word):
    assert any(word in problem for problem in validate(make_invoice(**changes), ORDERS, False))


def test_duplicate_is_caught():
    assert "Duplicate" in validate(make_invoice(), ORDERS, True)[0]


def test_vat_rounds_half_up():
    invoice = make_invoice(amount="750.50", vat="37.53", total="788.03")
    assert validate(invoice, ORDERS, False) == []


def test_missing_field_is_reported():
    raw = json.loads(make_invoice().model_dump_json())
    raw["total"] = None
    with pytest.raises(ExtractionError, match="total"):
        parse_fields(json.dumps(raw), TEXT)


def test_invented_value_is_reported():
    with pytest.raises(ExtractionError, match="invoice_no was not found"):
        parse_fields(make_invoice(invoice_no="INV-999").model_dump_json(), TEXT)


def test_failed_files_are_retried_but_processed_files_are_not(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "test.db"))
    database.setup()
    database.save_result("a", "a.pdf", make_invoice(), "Failed", "portal down")
    assert not database.is_finished("a")
    database.save_result("a", "a.pdf", make_invoice(), "Processed", "saved")
    assert database.is_finished("a")
    assert database.is_duplicate(make_invoice(), "b")
    assert not database.is_duplicate(make_invoice(), "a")


def test_waiting_copy_does_not_block_the_original(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "test.db"))
    database.setup()
    database.save_result("copy", "copy.pdf", make_invoice(), "Needs review", "Duplicate: already received")
    assert not database.is_duplicate(make_invoice(), "original")
    database.save_result("copy", "copy.pdf", make_invoice(), "Processed", "Approved by reviewer")
    assert database.is_duplicate(make_invoice(), "original")

from playwright.sync_api import expect, sync_playwright

from bot import config


def login(page):
    page.goto(config.PORTAL_URL)
    page.get_by_label("Username").fill(config.PORTAL_USERNAME)
    page.get_by_label("Password").fill(config.PORTAL_PASSWORD)
    page.get_by_role("button", name="Login").click()
    expect(page.get_by_role("heading", name="Add Invoice")).to_be_visible()


def enter_invoice(page, invoice):
    page.get_by_label("Supplier").fill(invoice["supplier"])
    page.get_by_label("TRN").fill(invoice["trn"])
    page.get_by_label("Invoice number").fill(invoice["invoice_no"])
    page.get_by_label("PO number").fill(invoice["po_number"])
    page.get_by_label("Invoice date").fill(invoice["invoice_date"])
    page.get_by_label("Amount (AED)").fill(invoice["amount"])
    page.get_by_label("VAT (AED)").fill(invoice["vat"])
    page.get_by_label("Total (AED)").fill(invoice["total"])
    page.get_by_role("button", name="Save invoice").click()

    status = page.get_by_role("status")
    expect(status).not_to_be_empty()
    return status.inner_text()


if __name__ == "__main__":
    test_invoice = {
        "supplier": "Marina Cleaning",
        "trn": "100000000000003",
        "invoice_no": "INV-003",
        "po_number": "PO-1003",
        "invoice_date": "2026-12-03",
        "amount": "500",
        "vat": "25",
        "total": "525",
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=300)
        page = browser.new_page()
        login(page)
        print(enter_invoice(page, test_invoice))
        browser.close()
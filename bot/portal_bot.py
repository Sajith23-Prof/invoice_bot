"""Data entry clerk: works in the finance portal through the browser."""
import re
import time
from contextlib import contextmanager

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect, sync_playwright

from bot import config


class PortalError(Exception):
    """A short, safe message. Playwright's own errors can show page contents."""


@contextmanager
def open_browser(headless=True, slow_mo=0):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, slow_mo=slow_mo)
        try:
            yield browser.new_page()
        finally:
            browser.close()


def login(page):
    for attempt in range(1, config.MAX_ATTEMPTS + 1):
        try:
            page.goto(config.PORTAL_URL)
            page.get_by_label("Username").fill(config.PORTAL_USERNAME)
            page.get_by_label("Password").fill(config.PORTAL_PASSWORD)
            page.get_by_role("button", name="Login").click()

            success = page.get_by_role("heading", name="Add Invoice")
            problem = page.get_by_text(re.compile("Invalid username|Server problem"))
            expect(success.or_(problem)).to_be_visible()
            if success.is_visible():
                return
            wrong_password = "Invalid" in problem.inner_text()
        except (PlaywrightError, AssertionError):
            wrong_password = False

        if wrong_password:  # trying again could lock a real account
            raise PortalError("Portal refused the username or password")
        if attempt < config.MAX_ATTEMPTS:
            time.sleep(attempt * 2)
    raise PortalError("Portal is not available. Are React and FastAPI running?")


def enter_invoice(page, invoice):
    """Type one invoice, save it, and return the portal's message."""
    try:
        page.get_by_label("Supplier").fill(invoice.supplier)
        page.get_by_label("TRN").fill(invoice.trn)
        page.get_by_label("Invoice number").fill(invoice.invoice_no)
        page.get_by_label("PO number").fill(invoice.po_number)
        page.get_by_label("Invoice date").fill(invoice.invoice_date.isoformat())
        page.get_by_label("Amount (AED)").fill(str(invoice.amount))
        page.get_by_label("VAT (AED)").fill(str(invoice.vat))
        page.get_by_label("Total (AED)").fill(str(invoice.total))
        page.get_by_role("button", name="Save invoice").click()

        status = page.get_by_role("status")
        expect(status).not_to_be_empty()
        return status.inner_text()
    except (PlaywrightError, AssertionError):
        # Not retried here: the portal may have saved it before the page failed.
        raise PortalError("The invoice form did not respond as expected")


def submit(page, invoice):
    """Turn the portal's message into a (status, reason) result."""
    message = enter_invoice(page, invoice)
    if message == f"Invoice {invoice.invoice_no} saved":
        return "Processed", message
    if message == "Invoice already exists":
        return "Needs review", "Portal says this invoice already exists"
    raise PortalError(f"Portal message: {message}")

"""Manager: runs every step in order.

python -m bot.main            read invoices with AI
python -m bot.main --no-ai    practice mode without an API key
python -m bot.main --show     show the browser while it works
"""
import argparse
import logging
from pathlib import Path

from bot import config, database, extractor, portal_bot, reporter, validator

log = logging.getLogger("invoicebot")


def setup_logging():
    Path(config.LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
    log.setLevel(logging.INFO)
    if not log.handlers:
        for handler in (logging.FileHandler(config.LOG_FILE, encoding="utf-8"), logging.StreamHandler()):
            handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
            log.addHandler(handler)


def record(file_id, filename, invoice, status, reason):
    database.save_result(file_id, filename, invoice, status, reason)
    level = logging.ERROR if status == "Failed" else logging.INFO
    log.log(level, "%s: %s - %s", filename, status, reason)


def read_and_check(use_ai):
    """Steps 1 and 2. Returns the invoices that are ready to enter."""
    orders = validator.load_orders()
    ready = []
    for path in sorted(Path(config.INVOICE_FOLDER).glob("*.pdf")):
        file_id = database.make_file_id(path)
        if database.is_finished(file_id):
            log.info("%s: skipped, already handled", path.name)
            continue
        try:
            invoice = extractor.extract_invoice(path, use_ai)
        except extractor.ExtractionError as error:
            record(file_id, path.name, None, "Needs review", str(error))
            continue
        except Exception as error:  # one bad file must not stop the batch
            record(file_id, path.name, None, "Failed", f"Could not read it ({type(error).__name__})")
            continue

        in_batch = any((i.trn, i.invoice_no) == (invoice.trn, invoice.invoice_no) for _, _, i in ready)
        duplicate = in_batch or database.is_duplicate(invoice, file_id)
        problems = validator.validate(invoice, orders, duplicate)
        if problems:
            record(file_id, path.name, invoice, "Needs review", "; ".join(problems))
        else:
            ready.append((file_id, path.name, invoice))
    return ready


def enter_all(ready, show):
    """Step 3. Enter the good invoices in the portal."""
    if not ready:
        return
    with portal_bot.open_browser(headless=not show, slow_mo=300 if show else 0) as page:
        try:
            portal_bot.login(page)
        except portal_bot.PortalError as error:
            for file_id, filename, invoice in ready:
                record(file_id, filename, invoice, "Failed", str(error))
            return
        for file_id, filename, invoice in ready:
            try:
                status, reason = portal_bot.submit(page, invoice)
            except portal_bot.PortalError as error:
                status, reason = "Failed", str(error)
                take_screenshot(page, filename)
            record(file_id, filename, invoice, status, reason)


def take_screenshot(page, filename):
    try:
        Path(config.SCREENSHOT_FOLDER).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=f"{config.SCREENSHOT_FOLDER}/{Path(filename).stem}.png")
    except Exception as error:
        log.warning("%s: no screenshot (%s)", filename, type(error).__name__)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-ai", action="store_true", help="practice mode without an API key")
    parser.add_argument("--show", action="store_true", help="show the browser")
    options = parser.parse_args()

    setup_logging()
    database.setup()
    log.info("Run started (%s)", "practice mode, no AI" if options.no_ai else "AI mode")
    enter_all(read_and_check(use_ai=not options.no_ai), options.show)
    path, counts = reporter.create_report()

    print("\nRESULTS")
    for status in reporter.STATUSES:
        print(f"  {status}: {counts[status]}")
    print(f"Report: {path}")
    if counts["Needs review"]:
        print("Next: python -m bot.review")


if __name__ == "__main__":
    main()

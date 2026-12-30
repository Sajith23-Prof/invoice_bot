"""Human review: a person decides what happens to each doubtful invoice."""
from bot import database, main, portal_bot, reporter
from bot.extractor import Invoice


def ask(row):
    print(f"\n{row['filename']}\n  Problem: {row['reason']}")
    if row["data"]:
        for name, value in Invoice.model_validate_json(row["data"]).model_dump().items():
            print(f"  {name}: {value}")
        choices = {"a": "approve", "r": "reject", "s": "skip"}
    else:
        print("  The fields could not be read, so it can't be approved here.")
        choices = {"r": "reject", "s": "skip"}
    question = ", ".join(f"{key} = {word}" for key, word in choices.items())
    while True:
        answer = input(f"  {question}: ").strip().lower()
        if answer in choices:
            return answer


def run():
    main.setup_logging()
    database.setup()
    waiting = database.get_results("Needs review")
    if not waiting:
        print("Nothing needs review.")
        return

    approved = []
    for row in waiting:
        answer = ask(row)
        if answer == "a":
            approved.append((row, Invoice.model_validate_json(row["data"])))
        elif answer == "r":
            main.record(row["file_id"], row["filename"],
                        Invoice.model_validate_json(row["data"]) if row["data"] else None,
                        "Rejected", f"Rejected by reviewer. {row['reason']}")

    if approved:
        with portal_bot.open_browser() as page:
            try:
                portal_bot.login(page)
            except portal_bot.PortalError as error:
                print(f"{error} Approved invoices are still waiting for review.")
                return
            for row, invoice in approved:
                try:
                    status, reason = portal_bot.submit(page, invoice)
                except portal_bot.PortalError as error:
                    # Keep it in review, so a person's decision is needed again.
                    status, reason = "Needs review", f"{row['reason']}; {error}"
                    main.take_screenshot(page, row["filename"])
                if status == "Processed":
                    reason = f"Approved by reviewer. Original problem: {row['reason']}"
                main.record(row["file_id"], row["filename"], invoice, status, reason)

    print(f"\nReport: {reporter.create_report()[0]}")


if __name__ == "__main__":
    run()

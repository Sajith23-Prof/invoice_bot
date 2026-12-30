import logging
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

logging.basicConfig(
    filename="output/logs/practice.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    try:
        page.goto("https://the-internet.herokuapp.com/login")
        logging.info("Opened login page")
        page.get_by_role("button", name="Login").click(timeout=5000)
        logging.info("Clicked the button")
        print("Success")
    except PlaywrightTimeoutError:
        logging.error("Page or button was not ready in time")
        page.screenshot(path="output/screenshots/error.png")
        print("Failed: check the log and screenshot")
    finally:
        browser.close()
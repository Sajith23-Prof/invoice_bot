from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=500)
    page = browser.new_page()

    # Part 1: dropdown
    page.goto("https://the-internet.herokuapp.com/dropdown")
    page.locator("#dropdown").select_option(label="Option 1")
    print("Selected value:", page.locator("#dropdown").input_value())

    # Part 2: upload
    page.goto("https://the-internet.herokuapp.com/upload")
    page.locator("#file-upload").set_input_files("practice/sample.txt")
    page.get_by_role("button", name="Upload").click()
    print("Uploaded file:", page.locator("#uploaded-files").inner_text())

    input("Press Enter to close the browser...")
    browser.close()
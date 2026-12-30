from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=500)
    page = browser.new_page()
    page.goto("https://the-internet.herokuapp.com/login")

    page.get_by_label("Username").fill("tomsmith")
    page.get_by_label("Password").fill("SuperSecrsword!")
    page.get_by_role("button", name="Login").click()

    message = page.locator("#flash").inner_text()
    print(message)

    page.screenshot(path="output/screenshots/login_result.png")
    input("Press Enter to close the browser...")
    browser.close()
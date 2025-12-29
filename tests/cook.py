from playwright.sync_api import sync_playwright
import json

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto("https://www.myntra.com")

    input("\n👉 Please log in manually in the opened browser.\n"
          "After login is complete, press ENTER here to save cookies...")

    storage = context.storage_state()   # dict with cookies + origins

    # Only save cookies part
    cookies = storage["cookies"]

    with open("../cookies.json", "w", encoding="utf-8") as f:
        json.dump(cookies, f, indent=2)

    print("\n✅ cookies.json saved with", len(cookies), "cookies.")

    context.close()
    browser.close()

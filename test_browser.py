
from firewall.dom_capture import (
    open_browser_page,
    capture_page_from_open_page,
    click_element,
    fill_input
)

url = "file:///C:/Users/HP/Downloads/%F0%9F%93%A5%20Download%20Dark%20Pattern%20Test%20Website.html"

playwright, browser, page = open_browser_page(url)

try:

    print("\n===== TEST 1: DOM CAPTURE =====")

    data = capture_page_from_open_page(page)

    print("Title:", data["title"])
    print("URL:", data["url"])
    print("Buttons:", len(data["buttons"]))
    print("Inputs:", len(data["inputs"]))

    print("\n===== TEST 2: INPUT FILLING =====")

    print(fill_input(
        page,
        "#email",
        "test@example.com"
    ))

    print("\n===== TEST 3: ADD TO CART =====")

    print(click_element(
        page,
        "#add-to-cart"
    ))

    print("\n===== TEST 4: VERIFY INTERACTION =====")

    print(
        "Cart status:",
        page.locator("#cart-status").inner_text()
    )

    print("\nAll browser tests finished.")

    input("\nPress Enter to close browser...")

finally:

    browser.close()
    playwright.stop()

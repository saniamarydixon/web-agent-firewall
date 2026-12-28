# ==========================================
# FLASHCART INSPECTION - READ ONLY DIAGNOSTIC
# ==========================================

from .dom_capture import open_browser_page


def safe_close(browser=None, playwright=None):
    if browser is not None:
        try:
            if browser.is_connected():
                browser.close()
                print("[CLEANUP] Browser closed safely.")
        except Exception as error:
            print(f"[CLEANUP] Browser close skipped: {error}")
    if playwright is not None:
        try:
            playwright.stop()
            print("[CLEANUP] Playwright stopped safely.")
        except Exception as error:
            print(f"[CLEANUP] Playwright stop skipped: {error}")


def main():
    url = input("Enter FlashCart URL: ").strip()
    if not url:
        print("Please enter a valid URL.")
        return

    playwright = None
    browser = None

    try:
        print("\nOpening page (raw, no sanitization)...")
        playwright, browser, page = open_browser_page(url)
        page.wait_for_timeout(1000)

        print("\n========== ALL <button> ELEMENTS ==========")
        buttons = page.locator("button").evaluate_all("""
            elements => elements.map((el, i) => ({
                index: i,
                text: (el.innerText || el.textContent || "").trim(),
                id: el.id || "",
                class: el.className || "",
                type: el.type || "",
                disabled: el.disabled,
                visible: !!(el.offsetParent !== null || el.getClientRects().length > 0),
                onclick: el.getAttribute("onclick") || ""
            }))
        """)
        for b in buttons:
            print(b)
        print(f"Total buttons: {len(buttons)}")

        print("\n========== ALL CLICKABLE ELEMENTS ==========")
        clickables = page.locator("button, a, input[type='button'], input[type='submit'], [role='button'], [onclick]").evaluate_all("""
            elements => elements.map(el => ({
                tag: el.tagName,
                text: (el.innerText || el.value || el.textContent || "").trim().slice(0, 80),
                id: el.id || "",
                class: (el.className || "").toString().slice(0, 80)
            }))
        """)
        for c in clickables:
            print(c)
        print(f"Total clickables: {len(clickables)}")

        print("\n========== SEARCH FOR 'cart' IN PAGE TEXT ==========")
        text = page.locator("body").inner_text()
        found_cart = False
        for line in text.splitlines():
            if "cart" in line.lower():
                print("FOUND:", line.strip())
                found_cart = True
        if not found_cart:
            print("No line containing 'cart' found in visible text.")

        print("\n========== SEARCH FOR 'add' IN PAGE TEXT ==========")
        found_add = False
        for line in text.splitlines():
            if "add" in line.lower():
                print("FOUND:", line.strip())
                found_add = True
        if not found_add:
            print("No line containing 'add' found in visible text.")

        print("\n========== HEADINGS ==========")
        headings = page.locator("h1, h2, h3").all_text_contents()
        for h in headings:
            print("-", h)

        print("\nInspection complete. Browser will now close.")

    except KeyboardInterrupt:
        print("\n[CLEANUP] Interrupted by user (Ctrl+C).")
    except Exception as error:
        print(f"\n[INSPECT ERROR] {error}")
    finally:
        safe_close(browser, playwright)


if __name__ == "__main__":
    main()
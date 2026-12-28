from playwright.sync_api import sync_playwright


# Existing FlashCart test website
FLASHCART_URL = "file:///C:/Users/HP/OneDrive/Desktop/project_s_8/FlashCart_AddToCart_Test.html"


def open_browser_page(url=FLASHCART_URL):
    """
    Open a webpage and keep the browser session alive.
    """

    playwright = sync_playwright().start()
    browser = None

    try:
        browser = playwright.chromium.launch(headless=False)

        page = browser.new_page()

        page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        return playwright, browser, page

    except Exception:
        if browser:
            browser.close()

        playwright.stop()
        raise


def capture_page_from_open_page(page):
    """
    Capture webpage information without closing the browser.
    """

    page.wait_for_load_state("domcontentloaded")

    page_data = page.evaluate("""
    () => {

        const getText = (element) =>
            (element.innerText || element.textContent || "")
            .trim()
            .slice(0, 500);

        return {

            title: document.title,

            url: window.location.href,

            headings: Array.from(
                document.querySelectorAll("h1, h2, h3")
            ).map(getText),

            buttons: Array.from(
                document.querySelectorAll(
                    "button, input[type='submit']"
                )
            ).map(element => ({
                text: getText(element) || element.value || "",
                id: element.id,
                disabled: element.disabled
            })),

            links: Array.from(
                document.querySelectorAll("a")
            ).map(element => ({
                text: getText(element),
                href: element.href
            })),

            inputs: Array.from(
                document.querySelectorAll(
                    "input, textarea, select"
                )
            ).map(element => ({
                type: element.type || element.tagName.toLowerCase(),
                id: element.id,
                name: element.name,
                value: element.value,
                checked: element.checked || false,
                label: element.labels
                    ? Array.from(element.labels).map(getText).join(" ")
                    : ""
            })),

            visible_text: document.body.innerText.slice(0, 10000)

        };
    }
    """)

    return page_data


def navigate_page(page, url):
    """
    Navigate to another webpage.
    The caller must authorize navigation through the firewall.
    """

    try:
        page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        return {
            "success": True,
            "url": page.url,
            "title": page.title()
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def click_element(page, selector):
    """
    Click a webpage element using a CSS selector.
    The caller must authorize the action first.
    """

    try:
        element = page.locator(selector)

        if element.count() != 1:
            return {
                "success": False,
                "error": "Selector must match exactly one element."
            }

        if not element.is_visible():
            return {
                "success": False,
                "error": "Element is not visible."
            }

        if not element.is_enabled():
            return {
                "success": False,
                "error": "Element is disabled."
            }

        element.click(timeout=10000)

        return {
            "success": True,
            "message": "Element clicked successfully.",
            "url": page.url
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def fill_input(page, selector, value):
    """
    Fill a webpage input field.
    The caller must authorize the action first.
    """

    try:
        element = page.locator(selector)

        if element.count() != 1:
            return {
                "success": False,
                "error": "Selector must match exactly one element."
            }

        if not element.is_visible():
            return {
                "success": False,
                "error": "Input is not visible."
            }

        if not element.is_enabled():
            return {
                "success": False,
                "error": "Input is disabled."
            }

        element.fill(value, timeout=10000)

        return {
            "success": True,
            "message": "Input filled successfully."
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def capture_page(url=FLASHCART_URL):
    """
    Open, capture and close the browser automatically.
    """

    playwright, browser, page = open_browser_page(url)

    try:
        return capture_page_from_open_page(page)

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":

    result = capture_page()

    print("\n===== DOM CAPTURE RESULTS =====")

    for key, value in result.items():
        print(f"\n{key.upper()}:")
        print(value)

from playwright.sync_api import sync_playwright


def open_browser_page(url):
    """
    Open a webpage and keep the browser session alive.
    The caller is responsible for closing the browser and Playwright.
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


def capture_page(url):
    """
    Original capture function.
    Opens, captures and closes the browser automatically.
    """

    playwright, browser, page = open_browser_page(url)

    try:
        return capture_page_from_open_page(page)

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":

    url = input("Enter website URL: ")

    result = capture_page(url)

    print("\n===== DOM CAPTURE RESULTS =====")

    for key, value in result.items():
        print(f"\n{key.upper()}:")
        print(value)

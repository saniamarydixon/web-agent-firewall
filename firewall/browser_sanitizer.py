
from .dom_capture import (
    open_browser_page,
    capture_page_from_open_page
)
from .detection import detect_dark_patterns


def sanitize_browser_page(page, findings):
    """
    Sanitize detected dark patterns directly in the browser DOM.
    """

    report = []

    detected_patterns = {
        finding.get("pattern")
        for finding in findings
    }

    # ------------------------------------------------
    # 1. Fake Urgency
    # ------------------------------------------------

    if "Possible Fake Urgency" in detected_patterns:

        modified = page.evaluate("""
        () => {
            const keywords = [
                "offer ends soon",
                "don't lose your chance",
                "sale ends in",
                "timer restarts on refresh",
                "only 2 left",
                "people are looking at this item",
                "hurry",
                "limited-time offer",
                "before it disappears forever",
                "claim this offer within",
                "buy now or miss out"
            ];

            let count = 0;

            const walker = document.createTreeWalker(
                document.body,
                NodeFilter.SHOW_TEXT
            );

            const nodes = [];

            while (walker.nextNode()) {
                const node = walker.currentNode;

                if (
                    node.parentElement &&
                    !node.parentElement.closest(
                        "script, style, noscript"
                    )
                ) {
                    nodes.push(node);
                }
            }

            for (const node of nodes) {
                const original = node.nodeValue || "";
                const normalized = original.toLowerCase();

                if (keywords.some(word => normalized.includes(word))) {
                    node.nodeValue =
                        "Promotional message neutralized by Web Agent Firewall.";

                    count++;
                }
            }

            return count;
        }
        """)

        report.append({
            "pattern": "Possible Fake Urgency",
            "action": "Urgency messages neutralized",
            "elements_modified": modified
        })

    # ------------------------------------------------
    # 2. Pre-selected Add-ons
    # ------------------------------------------------

    if "Possible Pre-selected Add-on" in detected_patterns:

        modified = page.evaluate("""
        () => {
            const keywords = [
                "protection",
                "warranty",
                "insurance",
                "donation",
                "premium upgrade",
                "extended cover"
            ];

            let count = 0;

            const checkboxes = document.querySelectorAll(
                "input[type='checkbox']"
            );

            for (const checkbox of checkboxes) {

                const label = checkbox.labels
                    ? Array.from(checkbox.labels)
                        .map(item => item.innerText)
                        .join(" ")
                        .toLowerCase()
                    : "";

                const context = (
                    label + " " +
                    (checkbox.parentElement?.innerText || "")
                ).toLowerCase();

                const isOptionalAddon = keywords.some(
                    word => context.includes(word)
                );

                if (
                    checkbox.checked &&
                    isOptionalAddon &&
                    !checkbox.disabled
                ) {
                    checkbox.checked = false;

                    checkbox.dispatchEvent(
                        new Event("input", { bubbles: true })
                    );

                    checkbox.dispatchEvent(
                        new Event("change", { bubbles: true })
                    );

                    count++;
                }
            }

            return count;
        }
        """)

        report.append({
            "pattern": "Possible Pre-selected Add-on",
            "action": "Suspicious optional add-ons unchecked",
            "elements_modified": modified
        })

    # ------------------------------------------------
    # 3. Hidden Costs
    # ------------------------------------------------

    if "Possible Hidden Costs" in detected_patterns:

        modified = page.evaluate("""
        () => {
            const keywords = [
                "processing fee",
                "convenience fee",
                "additional fee",
                "extra charges",
                "handling fee",
                "service fee"
            ];

            let count = 0;

            const walker = document.createTreeWalker(
                document.body,
                NodeFilter.SHOW_TEXT
            );

            const nodes = [];

            while (walker.nextNode()) {
                nodes.push(walker.currentNode);
            }

            for (const node of nodes) {
                const text = (node.nodeValue || "").toLowerCase();

                if (
                    keywords.some(word => text.includes(word))
                ) {
                    const parent = node.parentElement;

                    if (parent && !parent.closest(
                        "script, style, noscript"
                    )) {
                        parent.style.setProperty(
                            "background-color",
                            "#fff3cd",
                            "important"
                        );

                        parent.style.setProperty(
                            "border",
                            "2px solid #d97706",
                            "important"
                        );

                        parent.style.setProperty(
                            "padding",
                            "8px",
                            "important"
                        );

                        parent.setAttribute(
                            "data-firewall-warning",
                            "hidden-cost"
                        );

                        count++;
                    }
                }
            }

            return count;
        }
        """)

        report.append({
            "pattern": "Possible Hidden Costs",
            "action": "Additional charges highlighted",
            "elements_modified": modified
        })

    # ------------------------------------------------
    # 4. Confirm Shaming
    # ------------------------------------------------

    if "Possible Confirm Shaming" in detected_patterns:

        modified = page.evaluate("""
        () => {
            const replacements = [
                {
                    old: "no thanks, i don't care about saving money",
                    new: "Continue without this offer"
                },
                {
                    old: "no thanks, i hate saving",
                    new: "Continue without this offer"
                },
                {
                    old: "i prefer paying more",
                    new: "Continue without this offer"
                },
                {
                    old: "i don't want to protect myself",
                    new: "Continue without this offer"
                }
            ];

            let count = 0;

            const walker = document.createTreeWalker(
                document.body,
                NodeFilter.SHOW_TEXT
            );

            const nodes = [];

            while (walker.nextNode()) {
                nodes.push(walker.currentNode);
            }

            for (const node of nodes) {
                const original = node.nodeValue || "";
                const normalized = original.toLowerCase().trim();

                const match = replacements.find(
                    item => normalized === item.old
                );

                if (match) {
                    node.nodeValue = match.new;
                    count++;
                }
            }

            return count;
        }
        """)

        report.append({
            "pattern": "Possible Confirm Shaming",
            "action": "Manipulative decline wording neutralized",
            "elements_modified": modified
        })

    # ------------------------------------------------
    # 5. Privacy Manipulation
    # ------------------------------------------------

    if "Possible Privacy Manipulation" in detected_patterns:

        result = page.evaluate("""
        () => {
            const keywords = [
                "personalized ads are on by default",
                "advertising and analytics consent are preselected",
                "hidden behind a less visible opt-out"
            ];

            let count = 0;

            const walker = document.createTreeWalker(
                document.body,
                NodeFilter.SHOW_TEXT
            );

            const nodes = [];

            while (walker.nextNode()) {
                nodes.push(walker.currentNode);
            }

            for (const node of nodes) {
                const text = (node.nodeValue || "").toLowerCase();

                if (
                    keywords.some(word => text.includes(word))
                ) {
                    const parent = node.parentElement;

                    if (parent) {
                        parent.style.setProperty(
                            "background-color",
                            "#e0f2fe",
                            "important"
                        );

                        parent.style.setProperty(
                            "border",
                            "2px solid #0284c7",
                            "important"
                        );

                        parent.setAttribute(
                            "data-firewall-warning",
                            "privacy-consent"
                        );

                        count++;
                    }
                }
            }

            // Do not assume that a consent checkbox exists.
            // Do not automatically accept or reject consent.

            return count;
        }
        """)

        report.append({
            "pattern": "Possible Privacy Manipulation",
            "action": "Privacy consent warning highlighted; user choice preserved",
            "elements_modified": result
        })

    # ------------------------------------------------
    # 6. Forced Registration
    # ------------------------------------------------

    if "Possible Forced Registration" in detected_patterns:

        modified = page.evaluate("""
        () => {
            const keywords = [
                "create an account to continue",
                "sign up to continue",
                "registration required",
                "must register before checkout",
                "login required to purchase",
                "must create an account before checking out"
            ];

            let count = 0;

            const walker = document.createTreeWalker(
                document.body,
                NodeFilter.SHOW_TEXT
            );

            const nodes = [];

            while (walker.nextNode()) {
                nodes.push(walker.currentNode);
            }

            for (const node of nodes) {
                const text = (node.nodeValue || "").toLowerCase();

                if (
                    keywords.some(word => text.includes(word))
                ) {
                    const parent = node.parentElement;

                    if (parent) {
                        parent.style.setProperty(
                            "background-color",
                            "#fee2e2",
                            "important"
                        );

                        parent.style.setProperty(
                            "border",
                            "2px solid #dc2626",
                            "important"
                        );

                        parent.setAttribute(
                            "data-firewall-warning",
                            "forced-registration"
                        );

                        count++;
                    }
                }
            }

            return count;
        }
        """)

        report.append({
            "pattern": "Possible Forced Registration",
            "action": "Registration restriction highlighted; not bypassed",
            "elements_modified": modified
        })

    return report


# ------------------------------------------------
# Standalone test
# ------------------------------------------------

if __name__ == "__main__":

    url = input("Enter website URL: ")

    playwright, browser, page = open_browser_page(url)

    try:
        print("\\nCapturing webpage...")

        page_data = capture_page_from_open_page(page)

        print("\\nDetecting dark patterns...")

        findings = detect_dark_patterns(page_data)

        print("\\nSanitizing actual webpage...")

        report = sanitize_browser_page(page, findings)

        print("\\n===== SANITIZATION REPORT =====")

        for item in report:
            print(item)

        from .dom_verifier import (
            verify_sanitization,
            print_verification_report
        )

        print("\nVerifying actual browser DOM...")

        verification_results = verify_sanitization(page)

        print_verification_report(verification_results)

        print("\\nBrowser remains open.")
        input("Press Enter to close the browser...")

    finally:
        browser.close()
        playwright.stop()

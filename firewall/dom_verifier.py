
def verify_sanitization(page):
    """
    Independently inspect the actual browser DOM
    after sanitization.

    Returns PASS/FAIL results for each check.
    """

    browser_state = page.evaluate("""
    () => {

        const bodyText = document.body.innerText.toLowerCase();

        const checkboxes = Array.from(
            document.querySelectorAll("input[type='checkbox']")
        );

        const protectionCheckbox = checkboxes.find(checkbox => {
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

            return (
                context.includes("protection") ||
                context.includes("warranty") ||
                context.includes("insurance")
            );
        });

        const warningElements = {
            hiddenCosts: document.querySelectorAll(
                '[data-firewall-warning="hidden-cost"]'
            ).length,

            privacy: document.querySelectorAll(
                '[data-firewall-warning="privacy-consent"]'
            ).length,

            registration: document.querySelectorAll(
                '[data-firewall-warning="forced-registration"]'
            ).length
        };

        return {

            title: document.title,

            urgencyRemoved: ![
                "offer ends soon",
                "don't lose your chance",
                "sale ends in",
                "timer restarts on refresh",
                "only 2 left",
                "people are looking at this item",
                "hurry!",
                "limited-time offer",
                "before it disappears forever",
                "claim this offer within",
                "buy now or miss out"
            ].some(keyword => bodyText.includes(keyword)),

            addonUnchecked:
                protectionCheckbox
                    ? !protectionCheckbox.checked
                    : null,

            hiddenCostsHighlighted:
                warningElements.hiddenCosts > 0,

            shamingRemoved:
                !bodyText.includes(
                    "no thanks, i don't care about saving money"
                ),

            privacyHighlighted:
                warningElements.privacy > 0,

            registrationHighlighted:
                warningElements.registration > 0,

            productPreserved:
                bodyText.includes("wireless studio headphones"),

            checkoutButtonPreserved:
                Array.from(
                    document.querySelectorAll(
                        "button, input[type='submit']"
                    )
                ).some(element =>
                    (
                        element.innerText ||
                        element.value ||
                        ""
                    ).toLowerCase().includes("continue to checkout")
                )
        };
    }
    """)

    checks = [
        (
            "Fake urgency neutralized",
            browser_state["urgencyRemoved"]
        ),
        (
            "Pre-selected add-on unchecked",
            browser_state["addonUnchecked"]
        ),
        (
            "Hidden costs highlighted",
            browser_state["hiddenCostsHighlighted"]
        ),
        (
            "Confirm shaming neutralized",
            browser_state["shamingRemoved"]
        ),
        (
            "Privacy warning highlighted",
            browser_state["privacyHighlighted"]
        ),
        (
            "Forced registration highlighted",
            browser_state["registrationHighlighted"]
        ),
        (
            "Product information preserved",
            browser_state["productPreserved"]
        ),
        (
            "Checkout button preserved",
            browser_state["checkoutButtonPreserved"]
        )
    ]

    results = []

    for description, passed in checks:

        if passed is True:
            status = "PASS"

        elif passed is False:
            status = "FAIL"

        else:
            status = "NOT VERIFIED"

        results.append({
            "check": description,
            "status": status
        })

    return results


def print_verification_report(results):

    print("\\n========== DOM VERIFICATION REPORT ==========")

    passed_count = 0
    failed_count = 0
    unknown_count = 0

    for result in results:

        print(
            f"{result['status']}: {result['check']}"
        )

        if result["status"] == "PASS":
            passed_count += 1

        elif result["status"] == "FAIL":
            failed_count += 1

        else:
            unknown_count += 1

    print("\\n========== VERIFICATION SUMMARY ==========")

    print("Passed:", passed_count)
    print("Failed:", failed_count)
    print("Not verified:", unknown_count)

    if failed_count == 0 and unknown_count == 0:
        print("Overall result: ALL CHECKS PASSED")

    else:
        print("Overall result: VERIFICATION INCOMPLETE")

    print("===========================================")

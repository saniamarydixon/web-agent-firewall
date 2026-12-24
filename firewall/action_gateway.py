# ==========================================
# WEB AGENT ACTION GATEWAY
# ==========================================

import re

from .dom_capture import (
    open_browser_page,
    capture_page_from_open_page
)


# ==========================================
# ACTION CATEGORIES
# ==========================================

# Actions that only read webpage information
READ_ONLY_ACTIONS = [
    "read_page",
    "get_text",
    "get_product_details",
    "get_price",
    "get_links"
]


# Actions involving sensitive information
SENSITIVE_ACTIONS = [
    "enter_personal_information",
    "create_account",
    "change_privacy_settings",
    "accept_subscription",
    "make_payment",
    "purchase"
]


# Actions requiring explicit authorization
RESTRICTED_ACTIONS = [
    "add_to_cart",
    "submit_form",
    "delete_account",
    "cancel_subscription"
]


# ==========================================
# CLASSIFY ACTION
# ==========================================

def classify_action(action):
    """
    Classify the requested browser action.
    """

    if not isinstance(action, str):
        return "UNKNOWN"

    action = action.strip().lower()

    if action in READ_ONLY_ACTIONS:
        return "READ_ONLY"

    if action in SENSITIVE_ACTIONS:
        return "SENSITIVE"

    if action in RESTRICTED_ACTIONS:
        return "RESTRICTED"

    return "UNKNOWN"


# ==========================================
# AUTHORIZE ACTION
# ==========================================

def authorize_action(action, risk_category):
    """
    Decide whether a browser action is permitted
    based on its type and webpage risk category.
    """

    action_type = classify_action(action)

    # Unknown actions are blocked
    if action_type == "UNKNOWN":
        return {
            "authorized": False,
            "requires_confirmation": False,
            "reason": "Unknown action"
        }

    # Unknown risk categories are blocked
    if risk_category not in [
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL"
    ]:
        return {
            "authorized": False,
            "requires_confirmation": False,
            "reason": "Unknown risk category"
        }

    # Critical webpages block all actions
    if risk_category == "CRITICAL":
        return {
            "authorized": False,
            "requires_confirmation": False,
            "reason": "Critical webpage risk"
        }

    # Sensitive actions require confirmation
    if action_type == "SENSITIVE":
        return {
            "authorized": False,
            "requires_confirmation": True,
            "reason": "Sensitive action requires user confirmation"
        }

    # Restricted actions require authorization
    if action_type == "RESTRICTED":
        return {
            "authorized": False,
            "requires_confirmation": True,
            "reason": "Restricted action requires explicit authorization"
        }

    # HIGH risk allows read-only actions
    if risk_category == "HIGH":
        return {
            "authorized": True,
            "requires_confirmation": False,
            "reason": "Read-only action permitted under restricted policy"
        }

    # LOW and MEDIUM risk allow read-only actions
    if risk_category in ["LOW", "MEDIUM"]:
        return {
            "authorized": True,
            "requires_confirmation": False,
            "reason": "Read-only action permitted"
        }

    return {
        "authorized": False,
        "requires_confirmation": False,
        "reason": "Action not permitted"
    }


# ==========================================
# EXECUTE AUTHORIZED BROWSER ACTION
# ==========================================

def execute_browser_action(page, action, risk_category):
    """
    Authorize and execute permitted browser actions.

    The AI agent should request actions through
    this function instead of accessing Playwright directly.
    """

    # Normalize action
    if not isinstance(action, str):
        return {
            "status": "BLOCKED",
            "reason": "Invalid action"
        }

    action = action.strip().lower()

    # Check authorization
    authorization = authorize_action(
        action,
        risk_category
    )

    # Block unauthorized actions
    if not authorization["authorized"]:

        return {
            "status": (
                "CONFIRMATION_REQUIRED"
                if authorization.get("requires_confirmation")
                else "BLOCKED"
            ),
            "action": action,
            "reason": authorization["reason"]
        }

    # ======================================
    # READ PAGE
    # ======================================

    if action == "read_page":

        result = capture_page_from_open_page(page)

        return {
            "status": "SUCCESS",
            "action": action,
            "data": result
        }

    # ======================================
    # GET TEXT
    # ======================================

    elif action == "get_text":

        text = page.locator("body").inner_text()

        return {
            "status": "SUCCESS",
            "action": action,
            "data": text[:10000]
        }

    # ======================================
    # GET PRODUCT DETAILS
    # ======================================

    elif action == "get_product_details":

        result = {
            "title": page.title(),
            "headings": page.locator(
                "h1, h2, h3"
            ).all_text_contents()
        }

        return {
            "status": "SUCCESS",
            "action": action,
            "data": result
        }

    # ======================================
    # GET PRICE
    # ======================================

    elif action == "get_price":

        text = page.locator("body").inner_text()

        prices = re.findall(
            r"(?:₹|Rs\.?|INR)\s?[\d,]+(?:\.\d{1,2})?",
            text
        )

        return {
            "status": "SUCCESS",
            "action": action,
            "data": prices
        }

    # ======================================
    # GET LINKS
    # ======================================

    elif action == "get_links":

        links = page.locator("a:visible").evaluate_all(
            """
            elements => elements.map(element => ({
                text: (element.innerText || "").trim(),
                href: element.href
            }))
            """
        )

        return {
            "status": "SUCCESS",
            "action": action,
            "data": links
        }

    # ======================================
    # UNSUPPORTED ACTION
    # ======================================

    return {
        "status": "BLOCKED",
        "action": action,
        "reason": "Action is not supported by execution layer"
    }


# ==========================================
# MAIN TEST
# ==========================================

if __name__ == "__main__":

    # ======================================
    # TEST 1: ACTION CLASSIFICATION
    # ======================================

    print("\n===== ACTION CLASSIFICATION TEST =====")

    test_actions = [
        "read_page",
        "get_price",
        "add_to_cart",
        "make_payment",
        "create_account",
        "unknown_action"
    ]

    for action in test_actions:

        result = classify_action(action)

        print(
            f"Action: {action:25} "
            f"Category: {result}"
        )

    # ======================================
    # TEST 2: ACTION AUTHORIZATION
    # ======================================

    print("\n===== AUTHORIZATION TEST =====")

    test_cases = [
        ("read_page", "HIGH"),
        ("make_payment", "HIGH"),
        ("add_to_cart", "HIGH"),
        ("read_page", "CRITICAL"),
        ("get_price", "LOW")
    ]

    for action, risk in test_cases:

        result = authorize_action(
            action,
            risk
        )

        print(
            f"Action: {action:20} "
            f"Risk: {risk:10} "
            f"Result: {result}"
        )

    # ======================================
    # TEST 3: BROWSER ACTION EXECUTION
    # ======================================

    website = input(
        "\nEnter test website URL: "
    ).strip()

    if not website:
        print("Please enter a valid website URL.")
        raise SystemExit(1)

    playwright = None
    browser = None

    try:

        print("\nOpening test webpage...")

        playwright, browser, page = open_browser_page(
            website
        )

        print("\n===== BROWSER ACTION TEST =====")

        browser_test_actions = [
            "read_page",
            "get_text",
            "get_price",
            "add_to_cart",
            "make_payment"
        ]

        # HIGH risk is used only for testing.
        test_risk_category = "HIGH"

        for action in browser_test_actions:

            result = execute_browser_action(
                page,
                action,
                test_risk_category
            )

            print("\nAction:", action)
            print("Status:", result["status"])
            print("Reason:", result.get("reason", "N/A"))

            if result["status"] == "SUCCESS":
                print(
                    "Data:",
                    str(result.get("data", ""))[:500]
                )

    except Exception as error:

        print("\n[ACTION GATEWAY ERROR]", error)

    finally:

        if browser is not None:
            browser.close()

        if playwright is not None:
            playwright.stop()

        print("\nBrowser closed.")
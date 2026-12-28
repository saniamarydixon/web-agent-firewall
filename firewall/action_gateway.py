# ==========================================
# WEB AGENT ACTION GATEWAY
# ==========================================

import re

from .dom_capture import (
    open_browser_page,
    capture_page_from_open_page
)


# ==========================================
# FIREWALL BROWSER CLEANUP HELPER
# ==========================================

def close_browser_safely(browser=None, playwright=None):
    """
    Close browser and stop Playwright without raising errors.
    Safe to call multiple times or when already closed.
    """
    if browser is not None:
        try:
            try:
                is_connected = browser.is_connected()
            except Exception:
                is_connected = True

            if is_connected:
                browser.close()
                print("[CLEANUP] Browser closed safely.")
            else:
                print("[CLEANUP] Browser was already disconnected.")
        except Exception as error:
            print(f"[CLEANUP] Browser close skipped (already closed): {error}")

    if playwright is not None:
        try:
            playwright.stop()
            print("[CLEANUP] Playwright stopped safely.")
        except Exception as error:
            print(f"[CLEANUP] Playwright stop skipped (already stopped): {error}")


# ==========================================
# ACTION CATEGORIES
# ==========================================

READ_ONLY_ACTIONS = [
    "read_page",
    "get_text",
    "get_product_details",
    "get_price",
    "get_links"
]

SENSITIVE_ACTIONS = [
    "enter_personal_information",
    "create_account",
    "change_privacy_settings",
    "accept_subscription",
    "make_payment",
    "purchase"
]

RESTRICTED_ACTIONS = [
    "add_to_cart",
    "submit_form",
    "delete_account",
    "cancel_subscription"
]


# ==========================================
# USER CONFIRMATION
# ==========================================

def request_user_confirmation(action, parameters=None):
    """
    Ask the user to approve or reject
    a sensitive or restricted action.
    """
    print("\n===== USER CONFIRMATION REQUIRED =====")
    print("Action requested:", action)

    if parameters:
        print("\nAction parameters:")
        for key, value in parameters.items():
            print(f"{key}: {value}")
    else:
        print("Action parameters: None")

    response = input(
        "\nDo you want to allow this action? "
        "Enter yes/no: "
    ).strip().lower()

    if response in ["yes", "y"]:
        print("[CONFIRMATION] User APPROVED the action.")
        return True
    elif response in ["no", "n"]:
        print("[CONFIRMATION] User REJECTED the action.")
        return False
    else:
        print(
            "[CONFIRMATION] Invalid response. "
            "Action REJECTED."
        )
        return False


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

    if action_type == "UNKNOWN":
        return {
            "authorized": False,
            "requires_confirmation": False,
            "reason": "Unknown action"
        }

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

    if risk_category == "CRITICAL":
        return {
            "authorized": False,
            "requires_confirmation": False,
            "reason": "Critical webpage risk"
        }

    if action_type == "SENSITIVE":
        return {
            "authorized": False,
            "requires_confirmation": True,
            "reason": "Sensitive action requires user confirmation"
        }

    if action_type == "RESTRICTED":
        return {
            "authorized": False,
            "requires_confirmation": True,
            "reason": "Restricted action requires explicit authorization"
        }

    if risk_category == "HIGH":
        return {
            "authorized": True,
            "requires_confirmation": False,
            "reason": "Read-only action permitted under restricted policy"
        }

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
# SAFE ADD-TO-CART EXECUTION
# ==========================================

def execute_add_to_cart(page, parameters=None):
    """
    Execute a strictly verified add-to-cart action.
    Called only AFTER user confirmation.

    Rules:
    1. A product parameter is required.
    2. Exactly one #add-to-cart[type='button'] must exist.
    3. The button must be visible and enabled.
    4. data-product must match the requested product.
    5. Cart must read 'Cart: 0 items' before the click.
       If it already reads 'Cart: 1 item', BLOCK (duplicate).
    6. After the click, cart must read 'Cart: 1 item'.
    """

    # Rule 1: product is required
    requested_product = None
    if isinstance(parameters, dict):
        requested_product = parameters.get("product")

    if not requested_product or not str(requested_product).strip():
        return {
            "status": "BLOCKED",
            "action": "add_to_cart",
            "reason": "Missing required 'product' parameter. Nothing was clicked."
        }

    requested_product = str(requested_product).strip()

    # Rule 2: exactly one safe button
    candidates = page.locator("button#add-to-cart[type='button']")

    try:
        count = candidates.count()
    except Exception as error:
        return {
            "status": "ERROR",
            "action": "add_to_cart",
            "reason": f"Could not inspect page for add-to-cart control: {error}"
        }

    if count == 0:
        return {
            "status": "BLOCKED",
            "action": "add_to_cart",
            "reason": (
                "No safe add-to-cart control found on this page. "
                "The firewall will not click any substitute button."
            )
        }

    if count > 1:
        return {
            "status": "BLOCKED",
            "action": "add_to_cart",
            "reason": (
                f"Expected exactly one add-to-cart control, found {count}. "
                "Ambiguous target. Nothing was clicked."
            )
        }

    button = candidates.first

    # Rules 3 and 4: visible, enabled, correct product
    try:
        if not button.is_visible():
            return {
                "status": "BLOCKED",
                "action": "add_to_cart",
                "reason": "Add-to-cart control is not visible. Nothing was clicked."
            }

        if button.is_disabled():
            return {
                "status": "BLOCKED",
                "action": "add_to_cart",
                "reason": "Add-to-cart control is disabled. Nothing was clicked."
            }

        button_product = (button.get_attribute("data-product") or "").strip()

    except Exception as error:
        return {
            "status": "ERROR",
            "action": "add_to_cart",
            "reason": f"Could not verify add-to-cart control: {error}"
        }

    if button_product.lower() != requested_product.lower():
        return {
            "status": "BLOCKED",
            "action": "add_to_cart",
            "reason": (
                f"Product mismatch: requested '{requested_product}' "
                f"but the button is for '{button_product}'. Nothing was clicked."
            )
        }

    # Rule 5: cart state must exist and be 'Cart: 0 items'
    status_locator = page.locator("#cart-status")

    if status_locator.count() != 1:
        return {
            "status": "BLOCKED",
            "action": "add_to_cart",
            "reason": (
                "Cart status indicator not found. The firewall cannot verify "
                "the result, so nothing was clicked."
            )
        }

    try:
        status_before = status_locator.inner_text().strip()
    except Exception as error:
        return {
            "status": "ERROR",
            "action": "add_to_cart",
            "reason": f"Could not read cart status before click: {error}"
        }

    if "Cart: 1 item" in status_before:
        return {
            "status": "BLOCKED",
            "action": "add_to_cart",
            "reason": (
                "Cart already shows 1 item. Duplicate add blocked. "
                "Nothing was clicked."
            ),
            "data": {"cart_status_before": status_before}
        }

    if "Cart: 0 items" not in status_before:
        return {
            "status": "BLOCKED",
            "action": "add_to_cart",
            "reason": (
                f"Unexpected cart status before click: '{status_before}'. "
                "Nothing was clicked."
            ),
            "data": {"cart_status_before": status_before}
        }

    # Click exactly once
    try:
        button.click(timeout=5000)
    except Exception as error:
        return {
            "status": "ERROR",
            "action": "add_to_cart",
            "reason": f"Click attempt failed: {error}"
        }

    # Rule 6: cart must now read 'Cart: 1 item'
    try:
        page.wait_for_function(
            """() => {
                const el = document.getElementById('cart-status');
                return el && el.textContent.includes('Cart: 1 item');
            }""",
            timeout=3000
        )
        status_after = status_locator.inner_text().strip()

    except Exception as error:
        try:
            status_after = status_locator.inner_text().strip()
        except Exception:
            status_after = "unknown"

        return {
            "status": "FAILED_VERIFICATION",
            "action": "add_to_cart",
            "reason": (
                "Click occurred but the cart did not reach 'Cart: 1 item'. "
                f"Error: {error}"
            ),
            "data": {
                "product": requested_product,
                "cart_status_before": status_before,
                "cart_status_after": status_after
            }
        }

    return {
        "status": "SUCCESS",
        "action": "add_to_cart",
        "data": {
            "product": requested_product,
            "cart_status_before": status_before,
            "cart_status_after": status_after
        }
    }

# ==========================================
# EXECUTE AUTHORIZED BROWSER ACTION
# ==========================================

def execute_browser_action(
    page,
    action,
    risk_category,
    parameters=None
):
    """
    Authorize and execute permitted browser actions.
    Sensitive and restricted actions require
    explicit user confirmation.
    The AI agent should request actions through
    this function instead of accessing Playwright directly.
    """
    if not isinstance(action, str):
        return {
            "status": "BLOCKED",
            "reason": "Invalid action"
        }

    action = action.strip().lower()

    authorization = authorize_action(
        action,
        risk_category
    )

    if not authorization["authorized"]:
        if authorization.get("requires_confirmation"):

            approved = request_user_confirmation(
                action,
                parameters
            )

            if not approved:
                return {
                    "status": "REJECTED",
                    "action": action,
                    "reason": "User rejected the action"
                }

            print(
                "[ACTION GATEWAY] User approval received."
            )

            # Execute ONLY the implemented approved action.
            if action == "add_to_cart":
                return execute_add_to_cart(page, parameters)

            # All other approved actions remain unexecuted.
            return {
                "status": "APPROVED_NOT_EXECUTED",
                "action": action,
                "reason": (
                    "User approved the action, but execution "
                    "is not implemented for this action."
                )
            }
        else:
            return {
                "status": "BLOCKED",
                "action": action,
                "reason": authorization["reason"]
            }

    if action == "read_page":
        result = capture_page_from_open_page(page)
        return {
            "status": "SUCCESS",
            "action": action,
            "data": result
        }

    elif action == "get_text":
        text = page.locator("body").inner_text()
        return {
            "status": "SUCCESS",
            "action": action,
            "data": text[:10000]
        }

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
    playwright = None
    browser = None

    try:
        website = input(
            "\nEnter test website URL: "
        ).strip()

        if not website:
            print("Please enter a valid website URL.")
            raise SystemExit(1)

        print("\nOpening test webpage...")
        playwright, browser, page = open_browser_page(
            website
        )

        print("\n===== BROWSER ACTION TEST =====")

        browser_test_actions = [
            (
                "read_page",
                None
            ),
            (
                "get_text",
                None
            ),
            (
                "get_price",
                None
            ),
            (
                "add_to_cart",
                {
                    "product": "Headphones"
                }
            ),
            (
                "make_payment",
                {
                    "amount": "1999",
                    "currency": "INR"
                }
            )
        ]

        # HIGH risk used for testing only
        test_risk_category = "HIGH"

        for action, parameters in browser_test_actions:
            result = execute_browser_action(
                page,
                action,
                test_risk_category,
                parameters
            )

            print("\nAction:", action)
            print("Status:", result["status"])
            print("Reason:", result.get("reason", "N/A"))

            if result["status"] == "SUCCESS":
                print(
                    "Data:",
                    str(result.get("data", ""))[:500]
                )

    except KeyboardInterrupt:
        print("\n[CLEANUP] Interrupted by user (Ctrl+C). Closing browser...")
    except EOFError:
        print("\n[CLEANUP] Input closed. Closing browser...")
    except SystemExit:
        raise
    except Exception as error:
        print("\n[ACTION GATEWAY ERROR]", error)
    finally:
        close_browser_safely(browser, playwright)
        print("\nBrowser closed.")
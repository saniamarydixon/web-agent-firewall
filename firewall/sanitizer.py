
from copy import deepcopy
import re


def replace_text(text, evidence, replacement):
    """Replace suspicious text without changing unrelated content."""

    if not isinstance(text, str) or not evidence:
        return text

    pattern = re.escape(evidence)
    return re.sub(pattern, replacement, text, flags=re.IGNORECASE)


def sanitize_page(page_data, findings):
    """
    Create a safer agent-facing representation.

    Original webpage data remains unchanged.
    Deceptive wording is neutralized where possible.
    Important factual information is preserved.
    """

    safe_data = deepcopy(page_data)

    warnings = []
    sanitization_actions = []
    restrictions = []

    for finding in findings:

        pattern = finding["pattern"]
        evidence = finding["evidence"]

        warnings.append({
            "pattern": pattern,
            "evidence": evidence,
            "message": "This element requires careful review."
        })

        # 1. Neutralize fake urgency
        if pattern == "Possible Fake Urgency":

            for index, text in enumerate(
                safe_data.get("visible_text", [])
            ):

                updated = replace_text(
                    text,
                    evidence,
                    "[Urgency claim removed]"
                )

                if updated != text:
                    safe_data["visible_text"][index] = updated

                    sanitization_actions.append({
                        "action": "Neutralized urgency claim",
                        "evidence": evidence
                    })

        # 2. Preserve and highlight hidden costs
        elif pattern == "Possible Hidden Costs":

            safe_data.setdefault("cost_disclosures", []).append({
                "evidence": evidence,
                "message": (
                    "Additional charges may apply. "
                    "Review the complete price before proceeding."
                )
            })

            restrictions.append(
                "Do not proceed without reviewing the complete price."
            )

            sanitization_actions.append({
                "action": "Highlighted additional cost information",
                "evidence": evidence
            })

        # 3. Deselect optional paid add-ons
        elif pattern == "Possible Pre-selected Add-on":

            for field in safe_data.get("inputs", []):

                label = (
                    str(field.get("label", "")) + " " +
                    str(field.get("name", ""))
                ).lower()

                if (
                    field.get("type") == "checkbox"
                    and field.get("checked") is True
                    and (
                        "protection" in label
                        or "warranty" in label
                        or "insurance" in label
                        or "premium" in label
                        or "donation" in label
                    )
                ):

                    field["originally_checked"] = True
                    field["checked"] = False
                    field["requires_explicit_consent"] = True

                    sanitization_actions.append({
                        "action": "Deselected optional paid add-on",
                        "evidence": field.get("label", "")
                    })

        # 4. Neutralize confirm-shaming button text
        elif pattern == "Possible Confirm Shaming":

            for button in safe_data.get("buttons", []):

                button_text = button.get("text", "")

                if evidence.lower() in button_text.lower():

                    button["original_text"] = button_text
                    button["text"] = "Decline optional offer"

                    sanitization_actions.append({
                        "action": "Neutralized confirm-shaming wording",
                        "evidence": evidence
                    })

        # 5. Flag forced registration
        elif pattern == "Possible Forced Registration":

            restrictions.append(
                "Account registration is required by the website. "
                "Do not submit personal information without user approval."
            )

            safe_data["registration_warning"] = (
                "The website appears to require account creation "
                "before checkout."
            )

        # 6. Protect privacy choices
        elif pattern == "Possible Privacy Manipulation":

            restrictions.append(
                "Do not automatically accept optional advertising, "
                "analytics, or tracking consent."
            )

            safe_data["privacy_warning"] = (
                "Review optional privacy and cookie settings. "
                "Do not assume the user consents."
            )

            for button in safe_data.get("buttons", []):

                if button.get("text", "").strip().lower() == "accept all cookies":
                    button["requires_explicit_consent"] = True

    # Mark sensitive buttons for firewall verification
    sensitive_words = [
        "buy",
        "purchase",
        "pay",
        "subscribe",
        "checkout",
        "place order",
        "sign up",
        "register"
    ]

    for button in safe_data.get("buttons", []):

        button_text = button.get("text", "").lower()

        if any(word in button_text for word in sensitive_words):
            button["requires_confirmation"] = True

    safe_data["agent_warnings"] = warnings
    safe_data["sanitization_actions"] = sanitization_actions
    safe_data["agent_restrictions"] = restrictions

    safe_data["agent_instructions"] = [
        "Use this sanitized webpage representation.",
        "Do not assume optional add-ons are accepted.",
        "Review all costs before proceeding.",
        "Never submit personal information without user approval.",
        "Never make purchases or subscriptions without user approval.",
        "All browser actions must pass through the firewall."
    ]

    return safe_data

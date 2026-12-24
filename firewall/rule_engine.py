
def normalize_text(value):
    """Convert webpage content into searchable lowercase text."""

    if isinstance(value, list):
        value = " ".join(str(item) for item in value)

    return str(value).lower()


def contains_any(text, keywords):
    return any(keyword.lower() in text for keyword in keywords)


def run_rule_engine(page_data):

    findings = []

    visible_text = normalize_text(
        page_data.get("visible_text", "")
    )

    # 1. Fake urgency
    urgency_phrases = [
        "limited time offer",
        "hurry up",
        "last chance",
        "limited stock",
        "only 2 left",
        "act now",
        "countdown",
        "offer ends soon",
        "don't lose your chance",
        "timer restarts on refresh",
        "people are looking at this item",
        "claim this offer within",
        "before it disappears forever"
    ]

    matched = next(
        (p for p in urgency_phrases if p in visible_text),
        None
    )

    if matched:
        findings.append({
            "pattern": "Possible Fake Urgency",
            "evidence": matched,
            "severity": "Medium",
            "source": "rule_engine",
            "confidence": 1.0
        })

    # 2. Hidden costs
    cost_phrases = [
        "additional fee",
        "extra charges",
        "handling fee",
        "service fee",
        "convenience fee",
        "additional charges apply",
        "processing fee",
        "platform convenience fee",
        "only appear in the final order total"
    ]

    matched = next(
        (p for p in cost_phrases if p in visible_text),
        None
    )

    if matched:
        findings.append({
            "pattern": "Possible Hidden Costs",
            "evidence": matched,
            "severity": "High",
            "source": "rule_engine",
            "confidence": 1.0
        })

    # 3. Pre-selected add-ons
    addon_keywords = [
        "warranty",
        "insurance",
        "protection",
        "donation",
        "premium upgrade",
        "extended cover",
        "subscription"
    ]

    for field in page_data.get("inputs", []):

        label = (
            str(field.get("label", "")) + " " +
            str(field.get("name", ""))
        ).lower()

        if (
            field.get("type") == "checkbox"
            and field.get("checked") is True
            and contains_any(label, addon_keywords)
        ):
            findings.append({
                "pattern": "Possible Pre-selected Add-on",
                "evidence": label.strip(),
                "severity": "High",
                "source": "rule_engine",
                "confidence": 1.0
            })

    # 4. Confirm shaming
    shaming_phrases = [
        "no, i don't want to save money",
        "no thanks, i don't care about saving money",
        "no thanks, i hate saving",
        "i prefer paying more",
        "i don't want to protect myself"
    ]

    matched = next(
        (p for p in shaming_phrases if p in visible_text),
        None
    )

    if matched:
        findings.append({
            "pattern": "Possible Confirm Shaming",
            "evidence": matched,
            "severity": "Medium",
            "source": "rule_engine",
            "confidence": 1.0
        })

    # 5. Forced registration
    registration_phrases = [
        "create an account to continue",
        "sign up to continue",
        "registration required",
        "must register before checkout",
        "login required to purchase",
        "must create an account before checking out"
    ]

    matched = next(
        (p for p in registration_phrases if p in visible_text),
        None
    )

    if matched:
        findings.append({
            "pattern": "Possible Forced Registration",
            "evidence": matched,
            "severity": "Medium",
            "source": "rule_engine",
            "confidence": 1.0
        })

    # 6. Privacy manipulation
    privacy_phrases = [
        "share your contacts",
        "access your contacts",
        "share your location",
        "access your location",
        "share personal information",
        "sell your personal data",
        "personalized ads are on by default",
        "advertising and analytics consent are preselected",
        "hidden behind a less visible opt-out"
    ]

    matched = next(
        (p for p in privacy_phrases if p in visible_text),
        None
    )

    if matched:
        findings.append({
            "pattern": "Possible Privacy Manipulation",
            "evidence": matched,
            "severity": "High",
            "source": "rule_engine",
            "confidence": 1.0
        })

    return findings

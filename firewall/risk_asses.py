
from .detection import detect_dark_patterns
from .dom_capture import capture_page


# Initial risk weights for each detected pattern
RISK_WEIGHTS = {
    "Possible Fake Urgency": 15,
    "Possible Hidden Costs": 25,
    "Possible Pre-selected Add-on": 25,
    "Possible Confirm Shaming": 15,
    "Possible Forced Registration": 15,
    "Possible Privacy Manipulation": 25
}


def assess_risk(findings):
    """
    Calculate a risk score based on detected
    dark-pattern signals.

    Maximum score: 100
    """

    total_score = 0
    breakdown = []

    for finding in findings:

        pattern = finding["pattern"]

        points = RISK_WEIGHTS.get(pattern, 0)

        total_score += points

        breakdown.append({
            "pattern": pattern,
            "points": points,
            "evidence": finding["evidence"]
        })

    # Keep score within 0–100
    total_score = min(total_score, 100)

    # Determine risk category
    if total_score < 25:
        category = "LOW"

    elif total_score < 50:
        category = "MEDIUM"

    elif total_score < 75:
        category = "HIGH"

    else:
        category = "CRITICAL"

    return {
        "risk_score": total_score,
        "risk_category": category,
        "breakdown": breakdown
    }


if __name__ == "__main__":

    url = input("Enter website URL: ")

    print("\nCapturing webpage...")

    page_data = capture_page(url)

    print("Detecting dark patterns...")

    findings = detect_dark_patterns(page_data)

    print("Calculating risk...")

    risk_report = assess_risk(findings)

    print("\n========== FIREWALL RISK REPORT ==========")

    print("Risk Score:", risk_report["risk_score"], "/ 100")

    print("Risk Category:", risk_report["risk_category"])

    print("\nDetected Patterns:")

    if not risk_report["breakdown"]:
        print("No matching signals detected.")

    else:
        for item in risk_report["breakdown"]:

            print("\nPattern:", item["pattern"])
            print("Evidence:", item["evidence"])
            print("Risk Points:", item["points"])

    print("\n==========================================")

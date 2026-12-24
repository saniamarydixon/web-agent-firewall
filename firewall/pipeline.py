from .dom_capture import (
    open_browser_page,
    capture_page_from_open_page
)

from .detection import detect_dark_patterns
from .risk_asses import assess_risk
from .browser_sanitizer import sanitize_browser_page
from .dom_verifier import (
    verify_sanitization,
    print_verification_report
)


# ==========================================
# FIREWALL ENFORCEMENT
# ==========================================

def enforce_firewall(risk_category, verification_results):

    verification_passed = (
        bool(verification_results)
        and all(
            item.get("status") == "PASS"
            for item in verification_results
        )
    )

    if not verification_passed:
        return {
            "decision": "BLOCK",
            "agent_may_interact": False,
            "reason": "DOM verification failed or incomplete"
        }

    if risk_category == "CRITICAL":
        return {
            "decision": "BLOCK",
            "agent_may_interact": False,
            "reason": "Critical webpage risk detected"
        }

    if risk_category == "HIGH":
        return {
            "decision": "RESTRICT",
            "agent_may_interact": True,
            "reason": "Restricted interaction policy required"
        }

    if risk_category in ["LOW", "MEDIUM"]:
        return {
            "decision": "ALLOW",
            "agent_may_interact": True,
            "reason": "Risk is within permitted range"
        }

    return {
        "decision": "BLOCK",
        "agent_may_interact": False,
        "reason": "Unknown risk category"
    }


# ==========================================
# POST-SANITIZATION ASSESSMENT
# ==========================================

def post_sanitization_assessment(page):

    print("\n[7] Re-capturing sanitized webpage...")

    sanitized_page_data = capture_page_from_open_page(page)

    print("\n[8] Re-detecting remaining dark patterns...")

    remaining_findings = detect_dark_patterns(
        sanitized_page_data
    )

    # Display detailed remaining findings
    print("\n========== REMAINING FINDING DETAILS ==========")

    if remaining_findings:

        for item in remaining_findings:

            print("\nPattern:", item.get("pattern"))
            print("Sources:", item.get("sources"))
            print("Evidence:", item.get("evidence_items"))
            print("Reasons:", item.get("reasons"))

    else:
        print("No remaining dark patterns detected.")

    print("\n===============================================")

    print("\n[9] Calculating residual risk...")

    residual_risk = assess_risk(remaining_findings)

    remaining_patterns = [
        item["pattern"]
        for item in remaining_findings
    ]

    print("\n========== POST-SANITIZATION REPORT ==========")

    print(
        "Residual Risk Score:",
        residual_risk["risk_score"]
    )

    print(
        "Residual Risk Category:",
        residual_risk["risk_category"]
    )

    print("\nRemaining Patterns:")

    if remaining_patterns:

        for pattern in remaining_patterns:
            print("-", pattern)

    else:
        print("No patterns detected.")

    print("===============================================")

    return {
        "remaining_findings": remaining_findings,
        "remaining_patterns": remaining_patterns,
        "residual_risk_score": residual_risk["risk_score"],
        "residual_risk_category": residual_risk["risk_category"],
        "sanitized_page": sanitized_page_data
    }


# ==========================================
# MAIN FIREWALL PIPELINE
# ==========================================

def run_firewall(url):

    playwright = None
    browser = None

    try:

        # STEP 1: DOM CAPTURE
        print("\n[1] Opening browser and capturing webpage...")

        playwright, browser, page = open_browser_page(url)

        page_data = capture_page_from_open_page(page)

        # STEP 2: DARK PATTERN DETECTION
        print("\n[2] Detecting dark patterns...")

        findings = detect_dark_patterns(page_data)

        # STEP 3: INITIAL RISK ASSESSMENT
        print("\n[3] Assessing webpage risk...")

        risk_result = assess_risk(findings)

        score = risk_result["risk_score"]
        category = risk_result["risk_category"]

        print("\nInitial Risk Score:", score)
        print("Initial Risk Category:", category)

        # STEP 4: DOM SANITIZATION
        print("\n[4] Sanitizing actual browser DOM...")

        sanitization_report = sanitize_browser_page(
            page,
            findings
        )

        for item in sanitization_report:
            print(item)

        # STEP 5: DOM VERIFICATION
        print("\n[5] Verifying browser DOM...")

        verification_results = verify_sanitization(page)

        print_verification_report(verification_results)

        

        # STEP 7-9: POST-SANITIZATION ASSESSMENT
        post_result = post_sanitization_assessment(page)

        residual_score = post_result["residual_risk_score"]
        residual_category = post_result["residual_risk_category"]

        sanitized_page_data = post_result["sanitized_page"]
        # STEP 10: FINAL FIREWALL ENFORCEMENT
        print("\n[10] Enforcing firewall using residual risk...")

        enforcement = enforce_firewall(
            residual_category,
            verification_results
        )

        # FINAL RESULT
        result = {

            "url": url,

            # Initial assessment
            "initial_risk_score": score,
            "initial_risk_category": category,
            "initial_findings": findings,

            # Post-sanitization assessment
            "residual_risk_score": residual_score,
            "residual_risk_category": residual_category,
            "remaining_findings": post_result["remaining_findings"],
            "remaining_patterns": post_result["remaining_patterns"],

            # Firewall enforcement
            "decision": enforcement["decision"],
            "reason": enforcement["reason"],
            "agent_may_interact": enforcement["agent_may_interact"],

            # Sanitization and verification
            "sanitization_report": sanitization_report,
            "verification_results": verification_results,
            "sanitized_page": sanitized_page_data,

            # Browser session handles
            "_playwright": playwright,
            "_browser": browser,
            "_page": page
        }

        # FINAL REPORT
        print("\n========== FINAL FIREWALL REPORT ==========")

        print("Initial Risk:", score, category)

        print(
            "Residual Risk:",
            residual_score,
            residual_category
        )

        print(
            "Firewall Decision:",
            enforcement["decision"]
        )

        print(
            "Reason:",
            enforcement["reason"]
        )

        print(
            "Agent May Interact:",
            enforcement["agent_may_interact"]
        )

        print("\n============================================")

        return result

    except Exception:

        if browser:
            browser.close()

        if playwright:
            playwright.stop()

        raise


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    website = input("Enter website URL: ").strip()

    result = None

    try:

        result = run_firewall(website)

        print("\nBrowser remains open for inspection.")

        input("Press Enter to close the browser...")

    finally:

        if result:

            result["_browser"].close()

            result["_playwright"].stop()
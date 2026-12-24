from .rule_engine import run_rule_engine
from .ai_classifier import classify_dark_patterns


def combine_findings(rule_findings, ai_findings):
    """
    Combine rule-engine and AI findings.
    Keep only one main finding per pattern category.
    Preserve evidence from both engines.
    """

    combined = {}

    for finding in rule_findings + ai_findings:

        pattern = finding["pattern"]

        if pattern not in combined:

            combined[pattern] = {
                "pattern": pattern,
                "evidence": finding["evidence"],
                "evidence_items": [],
                "severity": finding.get("severity", "Medium"),
                "sources": [],
                "confidence_by_source": {},
                "reasons": []
            }

        current = combined[pattern]

        evidence = finding.get("evidence", "")

        if evidence and evidence not in current["evidence_items"]:
            current["evidence_items"].append(evidence)

        source = finding.get("source", "unknown")

        if source not in current["sources"]:
            current["sources"].append(source)

        if "confidence" in finding:
            current["confidence_by_source"][source] = (
                finding["confidence"]
            )

        if finding.get("reason"):
            current["reasons"].append(finding["reason"])

        # Keep the higher severity when engines disagree.
        if finding.get("severity") == "High":
            current["severity"] = "High"

    return list(combined.values())


def detect_dark_patterns(page_data):
    """
    Run both detection engines and combine their findings.
    """

    print("\n[Detection] Running rule engine...")

    rule_findings = run_rule_engine(page_data)

    print(
        "[Detection] Rule engine findings:",
        len(rule_findings)
    )

    print("\n[Detection] Running AI classifier...")

    try:
        ai_findings = classify_dark_patterns(page_data)

    except Exception as error:
        print("[Detection] AI classifier failed:", error)
        ai_findings = []

    print(
        "[Detection] AI classifier findings:",
        len(ai_findings)
    )

    print("\n[Detection] Combining findings...")

    combined_findings = combine_findings(
        rule_findings,
        ai_findings
    )

    print(
        "[Detection] Unique pattern categories:",
        len(combined_findings)
    )

    return combined_findings


if __name__ == "__main__":

    from .dom_capture import capture_page

    url = input("Enter website URL: ")

    page_data = capture_page(url)

    combined_findings = detect_dark_patterns(page_data)

    print("\n========== HYBRID DETECTION REPORT ==========")

    if not combined_findings:
        print("\nNo dark patterns detected.")

    for index, finding in enumerate(combined_findings, start=1):

        print(f"\nFinding {index}")
        print(f"Pattern: {finding['pattern']}")

        print("Evidence:")

        for evidence in finding["evidence_items"]:
            print(f"  - {evidence}")

        print(f"Sources: {finding['sources']}")
        print(f"Severity: {finding['severity']}")
        print(
            f"Confidence by source: "
            f"{finding['confidence_by_source']}"
        )

    print("\n=============================================")
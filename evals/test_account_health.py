"""
Evaluation Module for Task 2: TAM Account Health Summarizer.
Performs rule-based checks, determinism verification, quote truth checks,
and quality scoring for each account health test case.
"""
from typing import Dict, Any
from src.account_health.summarizer import AccountHealthSummarizer
from src.account_health.schemas import AccountHealthBrief


def evaluate_account_health_case(
    test_case: Dict[str, Any],
    summarizer: AccountHealthSummarizer
) -> Dict[str, Any]:
    """
    Evaluate a single Task 2 test case.
    Returns structured results: {id, name, task, type, passed, score, reason, details, output}.
    """
    case_id = test_case["id"]
    name = test_case["name"]
    case_type = test_case.get("type", "standard")
    account_id = test_case["account_id"]
    expected = test_case["expected"]

    # Run summarizer
    try:
        brief1: AccountHealthBrief = summarizer.summarize(account_id)
        # Second run to test determinism
        brief2: AccountHealthBrief = summarizer.summarize(account_id)
    except Exception as e:
        return {
            "id": case_id,
            "name": name,
            "task": "Task 2: Account Health",
            "type": case_type,
            "passed": False,
            "score": 0.0,
            "reason": f"Summarizer crashed with exception: {str(e)}",
            "details": {"error": str(e)},
            "output": None
        }

    checks = []

    # 1. Structure Check: 3 Required Sections Present (20% weight)
    exec_summary_ok = bool(brief1.executive_summary and len(brief1.executive_summary.split(".")) >= 2)
    talking_points_ok = len(brief1.recommended_talking_points) >= expected.get("min_talking_points", 3)
    structure_ok = exec_summary_ok and talking_points_ok and isinstance(brief1.open_risks, list)
    checks.append(("Three Required Sections Present", structure_ok, 0.20))

    # 2. Strict Determinism Check: Run 1 == Run 2 (25% weight)
    deterministic_ok = (brief1.model_dump() == brief2.model_dump())
    checks.append(("Deterministic Output (Run 1 == Run 2)", deterministic_ok, 0.25))

    # 3. Direct Quote Grounding & Truthfulness (25% weight)
    if brief1.open_risks:
        all_quotes_verified = all(r.quote_verified and bool(r.direct_quote.strip()) for r in brief1.open_risks)
        all_have_t_ids = all(bool(r.ticket_id and r.ticket_id.startswith("TCK-")) for r in brief1.open_risks)
        quotes_ok = all_quotes_verified and all_have_t_ids
    else:
        # If no risks expected (e.g. ACC-025 or healthy account), passes
        quotes_ok = True
    checks.append(("Verbatim Quote Grounding in Source Tickets", quotes_ok, 0.25))

    # 4. 90-Day Metrics Accuracy (15% weight)
    if "expected_total_90d" in expected:
        metrics_ok = (brief1.total_tickets_90d == expected["expected_total_90d"])
    else:
        metrics_ok = (brief1.total_tickets_90d >= 0)
    checks.append(("90-Day Filter & Metrics Accuracy", metrics_ok, 0.15))

    # 5. Risk Criteria / Edge-Case Satisfaction (15% weight)
    if expected.get("min_risks"):
        risk_crit_ok = len(brief1.open_risks) >= expected["min_risks"]
    elif "max_risks" in expected:
        risk_crit_ok = len(brief1.open_risks) <= expected["max_risks"]
    else:
        risk_crit_ok = True
    checks.append(("Risk Flag Criteria Alignment", risk_crit_ok, 0.15))

    # Compute weighted score
    total_score = sum(weight for desc, passed, weight in checks if passed)
    total_score = round(total_score, 2)
    all_passed = total_score >= 0.85

    reasons = [desc for desc, passed, _ in checks if not passed]
    reason_str = "All acceptance criteria met." if all_passed else f"Deficiencies: {', '.join(reasons)}"

    return {
        "id": case_id,
        "name": name,
        "task": "Task 2: Account Health",
        "type": case_type,
        "passed": all_passed,
        "score": total_score,
        "reason": reason_str,
        "details": {
            "checks": [{"check": c[0], "passed": c[1], "weight": c[2]} for c in checks],
            "total_tickets_90d": brief1.total_tickets_90d,
            "open_risks_count": len(brief1.open_risks),
            "deterministic": deterministic_ok
        },
        "output": brief1.model_dump()
    }

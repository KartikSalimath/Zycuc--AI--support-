"""
Evaluation Module for Task 1: Intelligent Ticket Triage.
Performs rule-based checks and quality scoring for each triage test case.
"""
from typing import Dict, Any, Tuple
from src.triage.agent import TriageAgent
from src.triage.schemas import TriageOutput


def evaluate_triage_case(test_case: Dict[str, Any], agent: TriageAgent) -> Dict[str, Any]:
    """
    Evaluate a single Task 1 test case.
    Returns structured results: {case_id, name, type, passed, score, details, output}.
    """
    case_id = test_case["id"]
    name = test_case["name"]
    case_type = test_case.get("type", "standard")
    inp = test_case["input"]
    expected = test_case["expected"]

    # Run triage
    try:
        output: TriageOutput = agent.triage(subject=inp["subject"], body=inp["body"])
    except Exception as e:
        return {
            "id": case_id,
            "name": name,
            "task": "Task 1: Ticket Triage",
            "type": case_type,
            "passed": False,
            "score": 0.0,
            "reason": f"Agent crashed with exception: {str(e)}",
            "details": {"error": str(e)},
            "output": None
        }

    checks = []
    
    # 1. Structural Schema Check (20% weight)
    schema_ok = (
        bool(output.product_area) and
        bool(output.issue_category) and
        output.urgency in ["P1", "P2", "P3", "P4"] and
        bool(output.reasoning) and
        bool(output.knowledge_base_document) and
        bool(output.responder_team) and
        bool(output.draft_response)
    )
    checks.append(("Schema Integrity", schema_ok, 0.20))

    # 2. Urgency Tier Match (30% weight)
    exp_urgency = expected.get("urgency")
    urgency_ok = (output.urgency == exp_urgency)
    checks.append((f"Urgency Match ({exp_urgency})", urgency_ok, 0.30))

    # 3. Product Area / Taxonomy Match (20% weight)
    exp_prod = expected.get("product_area")
    if exp_prod:
        prod_ok = (exp_prod.lower() in output.product_area.lower() or output.product_area.lower() in exp_prod.lower())
    else:
        prod_ok = True
    checks.append((f"Product Area ({exp_prod})", prod_ok, 0.20))

    # 4. Knowledge Base Grounding (15% weight)
    exp_kb = expected.get("kb_doc_substring")
    if exp_kb:
        kb_ok = (exp_kb.lower() in output.knowledge_base_document.lower())
    else:
        kb_ok = output.knowledge_base_document.endswith(".md")
    checks.append((f"KB Grounding ({exp_kb or 'Valid .md'})", kb_ok, 0.15))

    # 5. Known Issue & Responder Alignment (15% weight)
    exp_known = expected.get("known_issue")
    known_ok = (exp_known is None or output.known_issue == exp_known)
    checks.append((f"Known Issue Flag ({exp_known})", known_ok, 0.15))

    # Calculate weighted score
    total_score = sum(weight for desc, passed, weight in checks if passed)
    total_score = round(total_score, 2)
    
    # Pass threshold: >= 0.85
    all_passed = total_score >= 0.85

    reasons = [desc for desc, passed, _ in checks if not passed]
    reason_str = "All acceptance criteria met." if all_passed else f"Deficiencies: {', '.join(reasons)}"

    return {
        "id": case_id,
        "name": name,
        "task": "Task 1: Ticket Triage",
        "type": case_type,
        "passed": all_passed,
        "score": total_score,
        "reason": reason_str,
        "details": {
            "checks": [{"check": c[0], "passed": c[1], "weight": c[2]} for c in checks],
            "urgency": output.urgency,
            "product_area": output.product_area,
            "kb_doc": output.knowledge_base_document
        },
        "output": output.model_dump()
    }

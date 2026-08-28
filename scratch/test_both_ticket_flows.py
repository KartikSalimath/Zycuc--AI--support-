import json
from src.data_loader import load_accounts, load_tickets, load_knowledge_base
from src.triage.agent import TriageAgent
from src.account_health.summarizer import AccountHealthSummarizer
from evals.eval_runner import run_all_evaluations

def test_both_flows():
    print("=" * 80)
    print("TESTING FLOW 1: EXISTING COMPANY TICKET (TCK-1020)")
    print("=" * 80)
    tickets = load_tickets()
    accounts = load_accounts()
    
    tck_1020 = next((t for t in tickets if t.get("ticket_id") == "TCK-1020"), tickets[0])
    print(f"Loaded Existing Ticket: {tck_1020['ticket_id']} - {tck_1020['subject']}")
    
    agent = TriageAgent()
    res1 = agent.triage(subject=tck_1020["subject"], body=tck_1020["body"])
    print("Triage Result for Existing Ticket:")
    print(json.dumps(res1.model_dump(), indent=2))
    assert res1.urgency in ["P1", "P2", "P3", "P4"]
    assert res1.product_area != ""

    print("\n" + "=" * 80)
    print("TESTING FLOW 2: NEW / CUSTOM PROBLEM (NO EXISTING TICKET ID)")
    print("=" * 80)
    custom_subject = "Custom API Gateway Webhook Failure returning HTTP 502 on vendor payment trigger"
    custom_body = "Our custom ERP webhook integration is getting sporadic 502 Bad Gateway responses when triggering purchase order notifications via CloudSync endpoint."
    
    print(f"Custom Subject: {custom_subject}")
    print(f"Custom Body: {custom_body}")
    
    res2 = agent.triage(subject=custom_subject, body=custom_body)
    print("\nTriage Result for Custom Problem:")
    print(json.dumps(res2.model_dump(), indent=2))
    assert res2.urgency in ["P1", "P2", "P3", "P4"]
    assert res2.product_area != ""
    assert res2.responder_team != ""

    print("\n" + "=" * 80)
    print("TESTING EVALUATION HARNESS")
    print("=" * 80)
    report = run_all_evaluations(verbose=False)
    assert report["metadata"]["overall_quality_score"] == 1.0
    print(f"All 12 evaluation benchmarks passed: {report['metadata']['passed_test_cases']}/{report['metadata']['total_test_cases']}")

    print("\n>>> ALL FLOWS TESTED AND VERIFIED SUCCESSFULLY! <<<")

if __name__ == "__main__":
    test_both_flows()

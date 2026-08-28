import sys
from src.data_loader import load_accounts, load_tickets, load_knowledge_base
from src.triage.agent import TriageAgent
from src.account_health.summarizer import AccountHealthSummarizer
from evals.eval_runner import run_all_evaluations

def test_flows():
    print("Testing data loaders...")
    accounts, tickets, kb = load_accounts(), load_tickets(), load_knowledge_base()
    assert len(accounts) == 50, f"Expected 50 accounts, got {len(accounts)}"
    assert len(tickets) == 500, f"Expected 500 tickets, got {len(tickets)}"
    assert len(kb) == 9, f"Expected 9 KB docs, got {len(kb)}"
    print(f"Data loading verified: {len(accounts)} accounts, {len(tickets)} tickets, {len(kb)} KB docs.")

    print("\nTesting Ticket Triage flow...")
    agent = TriageAgent()
    t_sample = tickets[0]
    res = agent.triage(subject=t_sample['subject'], body=t_sample['body'])
    print(f"Triage Result: urgency={res.urgency}, product_area={res.product_area}, responder_team={res.responder_team}")
    assert res.urgency in ["P1", "P2", "P3", "P4"]

    print("\nTesting Account Health flow...")
    summarizer = AccountHealthSummarizer()
    brief = summarizer.summarize("ACC-002")
    print(f"Brief Generated for {brief.company_name} ({brief.account_id}): {brief.total_tickets_90d} tickets, {len(brief.open_risks)} open risks")
    assert brief.account_id == "ACC-002"
    assert len(brief.recommended_talking_points) > 0

    print("\nTesting Evaluation flow...")
    report = run_all_evaluations(verbose=False)
    assert report["metadata"]["overall_quality_score"] == 1.0
    print(f"Evaluation report verified: {report['metadata']['passed_test_cases']}/{report['metadata']['total_test_cases']} passed.")

    print("\nALL VERIFICATIONS PASSED SUCCESSFULLY.")

if __name__ == "__main__":
    test_flows()

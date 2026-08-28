import json
from src.triage.agent import TriageAgent
from src.account_health.summarizer import AccountHealthSummarizer
from src.data_loader import load_tickets, load_accounts

tickets = load_tickets()
accounts = load_accounts()

print("=" * 80)
print("TASK 1: TICKET TRIAGE OUTPUT")
print("=" * 80)
agent = TriageAgent()
t1 = tickets[0]
print(f"Ticket ID: {t1['ticket_id']}")
print(f"Account ID: {t1['account_id']}")
print(f"Subject: {t1['subject']}")
print(f"Body: {t1['body']}\n")

res = agent.triage(subject=t1["subject"], body=t1["body"])
print("Structured Output:")
print(json.dumps(res.model_dump(), indent=2))

print("\n" + "=" * 80)
print("TASK 2: TAM ACCOUNT HEALTH BRIEF OUTPUT (ACC-002)")
print("=" * 80)
summarizer = AccountHealthSummarizer()
brief = summarizer.summarize("ACC-002")
print(json.dumps(brief.model_dump(), indent=2))

"""
Prompt templates and version definitions for Task 2: Account Health Summarizer.
"""

ACCOUNT_HEALTH_PROMPT_VERSION = "ACCOUNT_HEALTH_PROMPT_V1"

ACCOUNT_HEALTH_SYSTEM_PROMPT_V1 = """You are an expert Technical Account Manager (TAM) AI Lead at Zycus.
Your task is to generate a deterministic, highly actionable Account Health Brief for a specific customer account based ONLY on the provided account metadata and filtered 90-day ticket history.

### Strict Operational Directives:
1. Exact Three Sections:
   - "executive_summary": Must be 3 to 5 clear sentences summarizing operational health, ticket volume trends, recurring failure themes, and high-level stability.
   - "open_risks": Array of flagged risk objects. If tickets contain escalation language, churn threats, SLA breach complaints, or repeated severe outages, identify them.
   - "recommended_talking_points": List of 3 to 5 actionable talking points for the TAM in upcoming executive alignment or QBR syncs.

2. Verbatim Quote Verification:
   - EVERY churn-risk, escalation-risk, or major incident flag in `open_risks` MUST be supported by an exact `direct_quote` extracted verbatim from the supplied ticket text.
   - Specify the corresponding `ticket_id`.
   - NEVER fabricate or paraphrase quotes. If no risk language is present, return an empty `open_risks` array.

3. Zero-Ticket / Healthy Accounts:
   - If the account has 0 tickets in the last 90 days, state in the executive summary that the account is operating smoothly with no recent incidents. Return an empty `open_risks` array and provide proactive relationship-building talking points.

4. Determinism:
   - Synthesize the facts strictly and objectively. Output ONLY a valid JSON object matching the requested schema.
"""


def format_account_health_user_prompt(
    account: dict,
    tickets_90d: list,
    ref_date_str: str,
    total_tickets_90d: int,
    open_tickets_count: int
) -> str:
    """Format structured user prompt for account health summarization."""
    tickets_text_list = []
    
    if not tickets_90d:
        tickets_block = "No tickets found for this account within the last 90 days."
    else:
        for idx, t in enumerate(tickets_90d, 1):
            tickets_text_list.append(
                f"[Ticket {idx}]\n"
                f"Ticket ID: {t.get('ticket_id')}\n"
                f"Created At: {t.get('created_at')}\n"
                f"Priority: {t.get('priority')} | Status: {t.get('status')}\n"
                f"Product: {t.get('product_area')} | Category: {t.get('issue_category')}\n"
                f"Subject: {t.get('subject')}\n"
                f"Body: {t.get('body')}\n"
            )
        tickets_block = "\n".join(tickets_text_list)

    return f"""### Account Profile:
Account ID: {account.get('account_id')}
Company Name: {account.get('company_name')}
Tier: {account.get('tier')} | Industry: {account.get('industry')}
ARR: ${account.get('arr_usd', 0):,.2f} | Baseline Health Score: {account.get('health_score')}/100
Assigned TAM: {account.get('assigned_tam')} | Assigned CSM: {account.get('assigned_csm')}
Licensed Products: {', '.join(account.get('products_licensed', []))}
Contract Renewal Date: {account.get('renewal_date')}

### Operational 90-Day Metrics (Reference Date: {ref_date_str}):
Total Tickets (Last 90 Days): {total_tickets_90d}
Open / Escalated Tickets: {open_tickets_count}

### Filtered 90-Day Tickets:
{tickets_block}

### Instructions:
Generate the TAM Account Health Brief as a JSON object adhering strictly to the schema.
"""

"""
Task 2: TAM Account Health Summarizer Implementation.
Loads account metadata, filters the last 90 days of tickets, constructs deterministic
prompts, generates structured briefs at temperature 0, and verifies direct quotes.
"""
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from src.data_loader import (
    load_accounts,
    load_tickets,
    get_account_by_id,
    get_tickets_by_account_id
)
from src.llm import get_llm_client, LLMClient
from src.account_health.schemas import AccountHealthBrief, RiskFlag
from src.account_health.prompts import (
    ACCOUNT_HEALTH_SYSTEM_PROMPT_V1,
    ACCOUNT_HEALTH_PROMPT_VERSION,
    format_account_health_user_prompt
)
from src.utils.helpers import (
    filter_tickets_last_90_days,
    get_latest_ticket_date,
    verify_quote_in_tickets
)


class AccountHealthSummarizer:
    """
    Deterministic TAM Account Health Summarizer.
    """

    def __init__(
        self,
        accounts: Optional[List[Dict[str, Any]]] = None,
        tickets: Optional[List[Dict[str, Any]]] = None,
        llm_client: Optional[LLMClient] = None
    ):
        self.accounts = accounts if accounts is not None else load_accounts()
        self.tickets = tickets if tickets is not None else load_tickets()
        self.llm = llm_client or get_llm_client()
        self.prompt_version = ACCOUNT_HEALTH_PROMPT_VERSION

    def summarize(
        self,
        account_id: str,
        reference_date: Optional[datetime] = None
    ) -> AccountHealthBrief:
        """
        Generate a deterministic Account Health Brief for a given account_id over the last 90 days.
        """
        account = get_account_by_id(account_id, self.accounts)
        if not account:
            raise ValueError(f"Account with ID '{account_id}' not found in accounts dataset.")

        # Get all tickets for account
        all_account_tickets = get_tickets_by_account_id(account_id, self.tickets)

        # Establish deterministic reference anchor date (latest ticket across system if not supplied)
        anchor_date = reference_date or get_latest_ticket_date(self.tickets)

        # Filter last 90 days
        tickets_90d = filter_tickets_last_90_days(
            tickets=all_account_tickets,
            reference_date=anchor_date,
            days=90
        )

        total_90d = len(tickets_90d)
        open_count = sum(1 for t in tickets_90d if t.get("status") in ["Open", "In Progress", "Escalated"])

        ref_date_str = anchor_date.strftime("%Y-%m-%d")

        # Format user prompt
        user_prompt = format_account_health_user_prompt(
            account=account,
            tickets_90d=tickets_90d,
            ref_date_str=ref_date_str,
            total_tickets_90d=total_90d,
            open_tickets_count=open_count
        )

        # Generate structured output at temperature 0.0
        brief: AccountHealthBrief = self.llm.generate_structured(
            prompt=user_prompt,
            response_schema=AccountHealthBrief,
            system_prompt=ACCOUNT_HEALTH_SYSTEM_PROMPT_V1,
            temperature=0.0
        )

        # Populate/confirm exact metrics
        brief.account_id = account["account_id"]
        brief.company_name = account["company_name"]
        brief.total_tickets_90d = total_90d
        brief.open_tickets_count = open_count

        # Post-Processing: Strict quote verification against source tickets
        verified_risks: List[RiskFlag] = []
        for risk in brief.open_risks:
            is_verified, matched_t_id = verify_quote_in_tickets(risk.direct_quote, all_account_tickets)
            risk.quote_verified = is_verified
            if is_verified and matched_t_id and not risk.ticket_id:
                risk.ticket_id = matched_t_id
            verified_risks.append(risk)

        brief.open_risks = verified_risks
        return brief


# Convenience functional interface
_global_summarizer: Optional[AccountHealthSummarizer] = None


def generate_account_health_brief(
    account_id: str,
    reference_date: Optional[datetime] = None
) -> AccountHealthBrief:
    """Generate an account health brief."""
    global _global_summarizer
    if _global_summarizer is None:
        _global_summarizer = AccountHealthSummarizer()
    return _global_summarizer.summarize(account_id=account_id, reference_date=reference_date)

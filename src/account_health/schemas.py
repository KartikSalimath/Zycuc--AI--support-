"""
Pydantic Schemas for Task 2: TAM Account Health Summarizer.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class RiskFlag(BaseModel):
    """Specific risk or escalation flag with direct source quote evidence."""
    risk_type: str = Field(..., description="Category of risk (e.g. Churn Risk, Escalation Risk, Operational Process Delay, SLA Breach)")
    severity: str = Field(..., description="Severity level: High, Medium, or Low")
    explanation: str = Field(..., description="Context and business impact of the flagged risk")
    direct_quote: str = Field(..., description="Exact verbatim quote extracted from the relevant ticket body or subject")
    ticket_id: str = Field(..., description="Ticket identifier from which the quote originated (e.g. TCK-1042)")
    quote_verified: bool = Field(default=True, description="True if quote was confirmed to exist verbatim in source ticket")


class AccountHealthBrief(BaseModel):
    """Deterministic Account Health Brief for Technical Account Managers."""
    account_id: str = Field(..., description="Account identifier (ACC-XXX)")
    company_name: str = Field(..., description="Enterprise customer name")
    executive_summary: str = Field(
        ...,
        description="Concise 3-5 sentence executive summary covering 90-day operational status, ticket trends, and overall stability."
    )
    open_risks: List[RiskFlag] = Field(
        default_factory=list,
        description="Identified open risks and flagged issues, each backed by verified direct ticket quotes."
    )
    recommended_talking_points: List[str] = Field(
        ...,
        description="Actionable, strategic talking points for the TAM in upcoming executive alignment or QBR meetings."
    )
    total_tickets_90d: int = Field(default=0, description="Total count of tickets logged within the 90-day window")
    open_tickets_count: int = Field(default=0, description="Count of unresolved/open/escalated tickets in 90-day window")

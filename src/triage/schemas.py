"""
Pydantic Schemas for Task 1: Intelligent Ticket Triage.
"""
from typing import Optional, Literal
from pydantic import BaseModel, Field


class TriageInput(BaseModel):
    """Input payload for the ticket triage agent."""
    subject: str = Field(..., description="Ticket subject line or summary")
    body: str = Field(..., description="Full ticket body, error logs, or inquiry")
    account_id: Optional[str] = Field(None, description="Optional associated account ID")


class TriageOutput(BaseModel):
    """Structured output produced by the ticket triage agent."""
    product_area: str = Field(
        ...,
        description="Target product module (e.g. AnalyticsHub, CloudSync, DataBridge Pro, SecureVault, WorkflowEngine, Billing, Onboarding, Authentication/SSO, Platform)"
    )
    issue_category: str = Field(
        ...,
        description="Category taxonomy (e.g. Bug, Performance, Configuration, Billing, Data Sync, Access/Permissions, Feature Request)"
    )
    urgency: Literal["P1", "P2", "P3", "P4"] = Field(
        ...,
        description="Urgency tier: P1 (Critical Outage/Blocker), P2 (Major Degradation), P3 (Minor/Standard Bug/Config), P4 (Informational/Billing)"
    )
    reasoning: str = Field(
        ...,
        description="Detailed explanation justifying the assigned urgency tier and classification"
    )
    known_issue: bool = Field(
        ...,
        description="True if the issue signature, error code, or scenario matches documented known issues in the KB"
    )
    knowledge_base_document: str = Field(
        ...,
        description="Relative filepath of the most relevant knowledge base document (e.g. 'products/databridge-pro.md')"
    )
    responder_team: str = Field(
        ...,
        description="Recommended engineering, support, or operations team for ticket dispatch"
    )
    draft_response: str = Field(
        ...,
        description="Professional, empathetic first-response message incorporating relevant KB remediation guidance"
    )

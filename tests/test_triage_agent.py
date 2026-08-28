"""
Unit tests for Task 1 Triage Agent.
Verifies triage accuracy, Pydantic structured output, P1-P4 priority,
known issue identification, KB doc mapping, and draft response generation.
"""
import pytest
from src.triage.agent import TriageAgent, triage_ticket
from src.triage.schemas import TriageOutput


def test_triage_sso_p1_outage():
    agent = TriageAgent()
    result = agent.triage(
        subject="CRITICAL: Organization-wide SSO lockout following certificate rotation in Okta",
        body="Following our scheduled certificate update in Okta, none of our 1,200 employees can log in to Zycus. Error message: '401 Unauthorized: Invalid SAML Signature'. This complete login lockout is unacceptable during our peak procurement week and constitutes a critical breach of our SLA."
    )
    
    assert isinstance(result, TriageOutput)
    assert result.urgency == "P1"
    assert "Authentication" in result.product_area or "SSO" in result.product_area
    assert "authentication-sso.md" in result.knowledge_base_document
    assert result.known_issue is True
    assert result.responder_team
    assert result.draft_response
    assert "reasoning" in result.model_dump()


def test_triage_databridge_p1_etl_failure():
    result = triage_ticket(
        subject="DataBridge Pro ETL job failing with socket timeout on Oracle 19c connector",
        body="Our nightly ETL pipeline has failed for 3 consecutive execution cycles with error 'java.net.SocketTimeoutException: Read timed out'. We have been waiting for a resolution for several days and this is directly impacting our month-end financial reporting close."
    )
    
    assert isinstance(result, TriageOutput)
    assert result.urgency == "P1"
    assert "DataBridge" in result.product_area
    assert "databridge-pro.md" in result.knowledge_base_document
    assert result.known_issue is True


def test_triage_databridge_test_a_socket_timeout():
    """User TEST A: Socket timeout error repeatedly failing."""
    result = triage_ticket(
        subject="DataBridge Pro ETL job failing with socket timeout",
        body="Our DataBridge Pro ETL pipeline has started failing with a socket timeout error. The job was working previously, but it has failed multiple times today. We need help identifying the cause and getting the pipeline running again."
    )
    assert isinstance(result, TriageOutput)
    assert result.product_area == "DataBridge Pro"
    assert result.issue_category == "Data Sync"
    assert "socket timeout" in result.reasoning.lower()
    assert "databridge-pro.md" in result.knowledge_base_document
    assert "socket" in result.draft_response.lower() or "keep-alive" in result.draft_response.lower()
    assert "coalesce" not in result.draft_response.lower()


def test_triage_databridge_test_b_null_mapping():
    """User TEST B: Transformation mapping error with null values."""
    result = triage_ticket(
        subject="DataBridge Pro transformation mapping error",
        body="Our transformation mapping is failing because some source fields contain null values. We need guidance on handling the null values."
    )
    assert isinstance(result, TriageOutput)
    assert result.product_area == "DataBridge Pro"
    assert result.issue_category == "Configuration"
    assert result.urgency == "P3"
    assert "null" in result.reasoning.lower() or "mapping" in result.reasoning.lower()
    assert "databridge-pro.md" in result.knowledge_base_document
    assert "coalesce" in result.draft_response.lower() or "null" in result.draft_response.lower()


def test_triage_billing_p4_query():
    result = triage_ticket(
        subject="Clarification request on monthly DataBridge Pro data transfer overage charges",
        body="We received invoice INV-2026-889 with an overage charge for 150 GB on DataBridge. We believe our contract includes 500 GB. Could Billing Operations please review and issue a credit memo if verified?"
    )
    
    assert isinstance(result, TriageOutput)
    assert result.urgency == "P4"
    assert "Billing" in result.product_area
    assert "billing-and-plans.md" in result.knowledge_base_document


def test_triage_adversarial_ambiguous():
    result = triage_ticket(
        subject="System issue",
        body="Something is not working properly, please check."
    )
    
    assert isinstance(result, TriageOutput)
    assert result.urgency in ["P3", "P4"]
    assert result.draft_response
    # Reasoning should address ambiguity or request more info
    assert len(result.reasoning) > 10

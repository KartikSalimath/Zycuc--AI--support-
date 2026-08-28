"""
Unit tests for Task 2 TAM Account Health Summarizer.
Verifies 90-day ticket filtering, 3 required brief sections,
direct ticket quote verification, determinism, and zero-ticket edge case handling.
"""
import pytest
from src.account_health.summarizer import AccountHealthSummarizer, generate_account_health_brief
from src.account_health.schemas import AccountHealthBrief


def test_summarize_at_risk_account():
    summarizer = AccountHealthSummarizer()
    brief = summarizer.summarize("ACC-002")
    
    assert isinstance(brief, AccountHealthBrief)
    assert brief.account_id == "ACC-002"
    assert brief.company_name
    assert brief.executive_summary
    assert len(brief.recommended_talking_points) >= 3
    assert brief.total_tickets_90d > 0
    
    # Check open risks and direct quote verification
    assert len(brief.open_risks) > 0
    for risk in brief.open_risks:
        assert risk.risk_type
        assert risk.direct_quote
        assert risk.ticket_id.startswith("TCK-")
        assert risk.quote_verified is True


def test_account_health_determinism():
    """Ensure calling summarize on the same account twice produces identical results."""
    summarizer = AccountHealthSummarizer()
    brief1 = summarizer.summarize("ACC-002")
    brief2 = summarizer.summarize("ACC-002")
    
    assert brief1.model_dump() == brief2.model_dump()


def test_summarize_zero_recent_tickets_account():
    """ACC-025 has 0 tickets in the last 90 days."""
    summarizer = AccountHealthSummarizer()
    brief = summarizer.summarize("ACC-025")
    
    assert isinstance(brief, AccountHealthBrief)
    assert brief.account_id == "ACC-025"
    assert brief.total_tickets_90d == 0
    assert brief.open_tickets_count == 0
    assert len(brief.open_risks) == 0
    assert brief.executive_summary
    assert len(brief.recommended_talking_points) >= 3


def test_invalid_account_id_raises():
    summarizer = AccountHealthSummarizer()
    with pytest.raises(ValueError) as exc_info:
        summarizer.summarize("ACC-999")
    assert "not found" in str(exc_info.value).lower()

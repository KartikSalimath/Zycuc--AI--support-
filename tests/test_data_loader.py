"""
Unit tests for src/data_loader.py.
Verifies accounts, tickets, and knowledge base document loading and validation.
"""
import pytest
import tempfile
import json
from pathlib import Path

from src.data_loader import (
    load_accounts,
    load_tickets,
    load_knowledge_base,
    get_account_by_id,
    get_tickets_by_account_id,
    DataLoaderError
)


def test_load_accounts_success():
    accounts = load_accounts()
    assert isinstance(accounts, list)
    assert len(accounts) == 50
    
    # Check first account structure
    acc0 = accounts[0]
    assert "account_id" in acc0
    assert "company_name" in acc0
    assert "tier" in acc0
    assert "arr_usd" in acc0
    assert "products_licensed" in acc0
    assert isinstance(acc0["products_licensed"], list)
    assert acc0["health_score"] >= 0 and acc0["health_score"] <= 100


def test_load_tickets_success():
    tickets = load_tickets()
    assert isinstance(tickets, list)
    assert len(tickets) == 500
    
    t0 = tickets[0]
    assert "ticket_id" in t0
    assert "account_id" in t0
    assert "created_at" in t0
    assert "subject" in t0
    assert "body" in t0
    assert t0["priority"] in ["P1", "P2", "P3", "P4"]
    assert t0["status"] in ["Open", "In Progress", "Resolved", "Closed", "Escalated"]


def test_load_knowledge_base_success():
    kb_docs = load_knowledge_base()
    assert isinstance(kb_docs, list)
    assert len(kb_docs) >= 9
    
    doc_paths = [doc.doc_path for doc in kb_docs]
    assert "billing/billing-and-plans.md" in doc_paths
    assert "onboarding/onboarding-guide.md" in doc_paths
    assert "products/analyticshub.md" in doc_paths
    assert "products/cloudsync.md" in doc_paths
    assert "products/databridge-pro.md" in doc_paths
    assert "products/securevault.md" in doc_paths
    assert "products/workflowengine.md" in doc_paths
    assert "troubleshooting/authentication-sso.md" in doc_paths
    assert "troubleshooting/performance-and-integrations.md" in doc_paths
    
    for doc in kb_docs:
        assert doc.title
        assert doc.content
        assert len(doc.sections) > 0


def test_get_account_by_id():
    acc = get_account_by_id("ACC-001")
    assert acc is not None
    assert acc["account_id"] == "ACC-001"
    
    # Case insensitivity
    acc_lower = get_account_by_id("acc-001")
    assert acc_lower is not None
    assert acc_lower["account_id"] == "ACC-001"
    
    # Non-existent
    non_existent = get_account_by_id("ACC-999")
    assert non_existent is None


def test_get_tickets_by_account_id():
    tickets_acc2 = get_tickets_by_account_id("ACC-002")
    assert len(tickets_acc2) > 0
    assert all(t["account_id"] == "ACC-002" for t in tickets_acc2)


def test_missing_file_raises_error():
    with pytest.raises(DataLoaderError) as exc_info:
        load_accounts("non_existent_file_path.json")
    assert "not found" in str(exc_info.value).lower()


def test_malformed_json_raises_error(tmp_path):
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{ unclosed json", encoding="utf-8")
    
    with pytest.raises(DataLoaderError) as exc_info:
        load_accounts(bad_file)
    assert "malformed json" in str(exc_info.value).lower()

"""
Unit tests for src/retrieval.py.
Verifies BM25 ranking, document matching accuracy, and snippet generation.
"""
import pytest
from src.retrieval import KBRetriever, retrieve_kb_context


def test_retriever_initialization():
    retriever = KBRetriever()
    assert len(retriever.corpus) >= 9
    assert retriever.avg_doc_len > 0
    assert len(retriever.idf) > 0


def test_retrieval_sso_query():
    query = "All users receiving 401 SAML Signature Verification Failed after certificate update in Okta"
    results = retrieve_kb_context(query, top_k=3)
    
    assert len(results) == 3
    top_doc = results[0]
    assert "authentication-sso.md" in top_doc["doc_path"]
    assert top_doc["score"] > 0
    assert "SSO" in top_doc["title"] or "Authentication" in top_doc["title"]
    assert top_doc["snippet"]


def test_retrieval_databridge_query():
    query = "DataBridge Pro ETL job failing with socket timeout on Oracle 19c connector code DBP-ETL-101"
    results = retrieve_kb_context(query, top_k=3)
    
    top_doc = results[0]
    assert "databridge-pro.md" in top_doc["doc_path"]
    assert top_doc["score"] > 0


def test_retrieval_billing_query():
    query = "Dispute over monthly DataBridge data transfer overage charges on invoice"
    results = retrieve_kb_context(query, top_k=3)
    
    top_doc = results[0]
    assert "billing-and-plans.md" in top_doc["doc_path"]
    assert top_doc["score"] > 0


def test_retrieval_securevault_query():
    query = "SV-ERR-301 Cryptographic Envelope Decryption Failure KMS key rotation"
    results = retrieve_kb_context(query, top_k=3)
    
    top_doc = results[0]
    assert "securevault.md" in top_doc["doc_path"]
    assert top_doc["score"] > 0


def test_retrieval_empty_query():
    results = retrieve_kb_context("", top_k=3)
    assert len(results) == 3
    assert results[0]["score"] == 0.0

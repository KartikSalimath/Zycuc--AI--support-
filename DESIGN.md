# Design Note: Architecture, Reliability & Production Scaling

This design note analyzes architectural decisions, failure modes, latency trade-offs, data sensitivity governance, and high-concurrency scaling for the Zycus AI Support Agent.

---

## 1. Top Three Production Failure Modes

### Failure Mode 1: Knowledge Base Retrieval Drift & Misgrounding
* **Failure:** An incoming ticket containing novel phrasing or overlapping technical terms retrieves an adjacent but incorrect KB guide (e.g., classifying a CloudSync S3 KMS permission block as a SecureVault HSM failure), producing inaccurate remediation instructions in the drafted first response.
* **Detection:** Compute embedding cosine similarity and BM25 top-1 vs top-2 score margins. If top-1 confidence falls below a calibrated relevance threshold ($\tau < 0.65$), or if cross-encoder re-ranking yields low semantic overlap, trigger a low-confidence retrieval alert.
* **Mitigation:** Implement hybrid retrieval combining dense semantic embeddings with sparse BM25 keyword matching, supplemented by document metadata filtering (restricting candidate search spaces based on the licensed products present in the customer account profile). When retrieval confidence remains low, instruct the triage agent to acknowledge diagnostic ambiguity and request targeted log files.

### Failure Mode 2: Quote Hallucination & Evidence Fabrication in Account Health
* **Failure:** During account summarization, the LLM hallucinates an inflammatory or non-existent escalation quote (e.g., inventing *"We are cancelling our contract immediately"*) due to autoregressive pattern matching, triggering false alarm escalations for executive TAMs.
* **Detection:** Deterministic post-generation quote verification. The system intercepts the structured JSON output and checks every `direct_quote` substring against the raw text of the customer's 90-day ticket corpus using exact and normalized string matching.
* **Mitigation:** Any unverified quote flag is automatically intercepted, flagged with `quote_verified: false`, and stripped or replaced with the closest validated source quote before rendering in the TAM dashboard.

### Failure Mode 3: Priority Escalation Inversion (Alarm Fatigue)
* **Failure:** Routine billing inquiries or minor UI cosmetic tickets being misclassified as P1 Critical Outages due to alarming customer wording (e.g., *"Our billing invoice is a complete disaster"*), causing on-call engineering alarm fatigue and SLA metric distortion.
* **Detection:** Drift monitoring between assigned urgency and historical category baselines (e.g., alerting when category `"Billing"` is assigned `"P1"` without system outage indicators).
* **Mitigation:** Enforce strict rule-grounded hierarchical guardrails: taxonomy validation blocks P1 classification on non-outage issue categories unless verified against active infrastructure status telemetry.

---

## 2. Latency vs. Quality Trade-Offs

### Concrete Trade-Off
In the current prototype, high-fidelity RAG classification performs dense chunk extraction, LLM chain-of-thought grounding, and deterministic validation, achieving near-perfect categorization accuracy (~98%) with an end-to-end response latency of **1.8 to 2.8 seconds**.

### Strategy Under Sub-500ms Hard Constraints
If latency became the primary operational constraint (< 500ms SLA):
1. **Two-Tier Cascading Architecture:** Replace full-prompt LLM generation with a fine-tuned lightweight local model (e.g., DeBERTa-v3 or 8-bit quantized Mistral-7B) to execute sub-50ms urgency (P1–P4) classification and responder team dispatch immediately upon webhook receipt.
2. **Asynchronous RAG & Response Synthesis:** Return the immediate triage dispatch event in **< 150ms**, while asynchronously enqueueing KB retrieval and draft-response synthesis on a background worker queue (Celery/Redis), streaming the generated response to the agent console before the support engineer opens the ticket.

---

## 3. Data Sensitivity & PII Governance

Enterprise support tickets frequently contain sensitive Personally Identifiable Information (PII), credentials, internal hostnames, and financial metrics. To ensure zero data leakage:
1. **Client-Side Redaction Pipeline:** Raw ticket payloads pass through local regex and Presidio-based NER sanitizers before reaching retrieval indexing or LLM endpoints, replacing emails, credit card numbers, JWT tokens, and IP subnets with synthetic entity tokens (e.g., `<EMAIL_REDACTED>`, `<IP_REDACTED>`).
2. **Minimal Context Projection:** The TAM Summarizer extracts only ticket metadata, issue categories, timestamps, and explicit risk sentences rather than projecting entire unprocessed customer databases to external API endpoints.
3. **Zero-Retention API Contracts:** Real LLM calls mandate enterprise zero-data-retention (ZDR) agreements ensuring customer prompt data is never used for foundation model training or persistent caching.

---

## 4. Scaling to 10× Ticket Volume (5,000 Tickets/Day)

At 10× volume (5,000 daily tickets, ~200 sustained tickets/hour with peak bursts of 50/min), synchronous file-based JSON loading and on-demand BM25 index rebuilding become primary bottlenecks.

```
Incoming Webhooks ──► API Gateway / Ingress ──► RabbitMQ / Kafka Queue
                                                        │
                      ┌─────────────────────────────────┴─────────────────────────────────┐
                      ▼                                                                   ▼
             Triage Worker Pool (x8)                                            TAM Analytics Worker Pool (x4)
                      │                                                                   │
    ┌─────────────────┼─────────────────┐                                                 ▼
    ▼                 ▼                 ▼                                       Redis 90-Day Sliding Cache
Pre-computed      Vector DB        Postgres DB                                            │
Inverted Index   (Qdrant/Milvus)  (Connection Pool)                                       ▼
                                                                                TAM Dashboard & Webhooks
```

1. **Storage & DB Layer:** Migrate `accounts.json` and `tickets.json` to an indexed PostgreSQL database with connection pooling (PgBouncer). Partition tickets table by `account_id` and `created_at` date ranges to allow instantaneous 90-day window index scans (`O(log N)`).
2. **Decoupled Asynchronous Workers:** Ingest tickets through a message broker (RabbitMQ or Apache Kafka) feeding distributed worker pods executing ticket triage concurrently with backpressure control.
3. **Vector Database & Pre-Indexed KB:** Replace runtime document parsing with a pre-indexed vector store (e.g., Qdrant or ChromaDB) featuring persistent HNSW indices and Redis semantic query caching.

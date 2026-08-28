# Zycus Enterprise AI Support Agent

Production-style AI engineering prototype built for the **Zycus AI Engineer – Product Support Intern** assignment. 

This repository delivers an end-to-end intelligent support solution comprising **Intelligent Ticket Triage** (Task 1), **TAM Account Health Summarization** (Task 2), an automated **Evaluation Harness** (Task 3), and an interactive **Streamlit Dashboard**.

---

## 1. System Architecture

```
                               ┌─────────────────────────────┐
                               │   Streamlit Web App / CLI   │
                               │          (app.py)           │
                               └──────────────┬──────────────┘
                                              │
                      ┌───────────────────────┼───────────────────────┐
                      ▼                       ▼                       ▼
           ┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
           │ Task 1: Triage      │ │ Task 2: TAM Health  │ │ Task 3: Evals       │
           │ (src/triage/)       │ │ (src/account_health)│ │ (evals/)            │
           └──────────┬──────────┘ └──────────┬──────────┘ └──────────┬──────────┘
                      │                       │                       │
                      ▼                       ▼                       ▼
           ┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
           │  BM25 KB Retrieval  │ │  90-Day Filter &    │ │ Hybrid Scorer       │
           │  (src/retrieval.py) │ │  Deterministic RAG  │ │ (Rule + Semantic)   │
           └──────────┬──────────┘ └──────────┬──────────┘ └──────────┬──────────┘
                      │                       │                       │
                      └───────────────────────┼───────────────────────┘
                                              │
                                              ▼
                      ┌──────────────────────────────────────┐
                      │  Unified LLM Client (src/llm.py)     │
                      │  (OpenAI / Gemini / Offline Engine)  │
                      └───────────────────────┬──────────────┘
                                              │
                                              ▼
                      ┌──────────────────────────────────────┐
                      │  Data Loader (src/data_loader.py)    │
                      │  - 500 Tickets (data/tickets.json)   │
                      │  - 50 Accounts (data/accounts.json)  │
                      │  - 9 KB Docs (data/knowledge-base/)  │
                      └──────────────────────────────────────┘
```

---

## 2. Key Features

- **Intelligent Ticket Triage (Task 1 - 30 Marks):**
  - Instant classification of product area, issue category taxonomy, and urgency rating (**P1, P2, P3, P4**).
  - Grounded against 9 official Zycus Knowledge Base technical guides.
  - Automated known issue error code detection (e.g. `SSO-ERR-101`, `DBP-ETL-101`, `WFE-ERR-200`, `CS-403`, `AH-504`).
  - Automated responder team routing and polite, empathetic first-response drafting.
  - Strict Pydantic output validation with uncertainty handling for ambiguous inputs.

- **TAM Account Health Summarizer (Task 2 - 25 Marks):**
  - Filters customer ticket history over the **last 90 days** using deterministic reference date anchoring.
  - Synthesizes the exact **three required conceptual sections**:
    1. *Executive Summary* (3–5 sentences)
    2. *Open Risks & Flagged Issues* (backed by mandatory direct quotes)
    3. *Recommended Talking Points* (actionable TAM checklist)
  - **Verbatim Quote Verification:** Strict post-processing audit confirming every direct quote exists verbatim in source tickets.
  - Fully deterministic execution via temperature 0 and sorted ticket ingest.

- **Automated Evaluation Harness (Task 3 - 20 Marks):**
  - 12 comprehensive evaluation test cases (6 for Task 1, 6 for Task 2).
  - Includes **adversarial test cases** for both tasks (ambiguous inputs, 0-ticket accounts, conflicting sentiment).
  - Hybrid scoring model: rule-based structural checks + semantic criteria checks.
  - Generates standardized pass/fail metrics, 0.0–1.0 quality scores, and exports `eval_report.json`.

- **Enterprise Streamlit Web Application (Bonus 1):**
  - Modern, responsive 3-tab user interface for interactive ticket analysis, account health exploration, and live benchmark execution.

- **CI/CD Automation & Prompt Versioning (Bonus 3 & 4):**
  - GitHub Actions workflow (`.github/workflows/eval.yml`) running tests and evaluation harness on every commit.
  - Explicit prompt versioning identifiers (`TRIAGE_PROMPT_V1`, `ACCOUNT_HEALTH_PROMPT_V1`).

---

## 3. Quickstart & Installation

### Prerequisites
- Python 3.11 or 3.12 installed.

### Setup Instructions

```bash
# 1. Clone the repository
git clone https://github.com/your-username/ZYCUS-AI-SUPPORT-AGENT.git
cd ZYCUS-AI-SUPPORT-AGENT

# 2. Create and activate a virtual environment
# Windows:
python -m venv venv
venv\Scripts\activate

# Linux / macOS:
# python3 -m venv venv
# source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
# Copy .env.example to .env
copy .env.example .env   # (or cp .env.example .env on Unix)
```

### Environment Configuration (`.env`)
The system works **out-of-the-box in high-fidelity deterministic offline mode** without requiring any paid API keys. If you wish to use live LLM inference:

```ini
LLM_PROVIDER=openai
LLM_API_KEY=sk-your-actual-api-key
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.0
```

---

## 4. Running the Application & Evaluation

### Launch the Streamlit Web Application
```bash
python -m streamlit run app.py
```
Or simply run `./run.bat` (Windows command prompt) or `.\run.ps1` (PowerShell).
Open your browser at `http://localhost:8501`.

### Run the Evaluation Harness CLI
```bash
python -m evals.eval_runner
```

### Run Pytest Unit Tests
```bash
python -m pytest tests/ -v
```

---

## 5. Sample Runs & Output Examples

### Task 1 Sample Run: Critical SSO Lockout Ticket

#### Input:
```text
Subject: CRITICAL: Organization-wide SSO lockout following certificate rotation in Okta
Body: Following our scheduled certificate update in Okta, none of our 1,200 employees can log in to Zycus. Error message: '401 Unauthorized: Invalid SAML Signature'. This complete login lockout is unacceptable during our peak procurement week and constitutes a critical breach of our SLA.
```

#### Structured Output:
```json
{
  "product_area": "Authentication/SSO",
  "issue_category": "Access/Permissions",
  "urgency": "P1",
  "reasoning": "Organization-wide single sign-on authentication failure preventing all enterprise users from accessing the system.",
  "known_issue": true,
  "knowledge_base_document": "troubleshooting/authentication-sso.md",
  "responder_team": "Authentication & Identity Engineering",
  "draft_response": "Hello,\n\nWe have escalated this critical SSO authentication lockout to our Authentication & Identity Engineering team. As detailed in our SSO guide (troubleshooting/authentication-sso.md), we are actively investigating the SAML signature and certificate verification status. We will provide an update within 30 minutes.\n\nBest regards,\nZycus Enterprise Support"
}
```

---

### Task 2 Sample Run: Account Health Brief (`ACC-002`)

#### Input:
`Account ID: ACC-002 (Nexus Energy Holdings, Strategic Tier, $850,000 ARR)`

#### Structured Output:
```json
{
  "account_id": "ACC-002",
  "company_name": "Nexus Energy Holdings",
  "executive_summary": "Nexus Energy Holdings (ACC-002) has logged 14 support tickets over the past 90 days, with 6 currently open or escalated. While core infrastructure remains active, recent critical severity incidents and integration bottlenecks require structured TAM intervention. Addressing open risk flags prior to upcoming renewal discussions will be pivotal for account retention.",
  "open_risks": [
    {
      "risk_type": "Churn & Escalation Risk",
      "severity": "High",
      "explanation": "Customer has explicitly expressed dissatisfaction regarding unresolved critical incidents and highlighted contractual renewal risks.",
      "direct_quote": "If this outage isn't resolved by tomorrow we will be forced to reconsider our contract renewal.",
      "ticket_id": "TCK-1015",
      "quote_verified": true
    }
  ],
  "recommended_talking_points": [
    "Acknowledge recent P1 incident escalations and review the engineering post-mortem and permanent remediation plan.",
    "Establish a bi-weekly technical sync between Zycus integration engineers and customer system administrators.",
    "Review configuration of DataBridge Pro and SSO certificate rotation procedures to prevent repeat socket timeouts and lockout events.",
    "Reaffirm SLA commitments and schedule executive alignment prior to contract renewal."
  ],
  "total_tickets_90d": 14,
  "open_tickets_count": 6
}
```

---

## 6. Evaluation Harness Results (`eval_report.json`)

The evaluation runner tests 12 scenarios across rule integrity, priority assignment, quote verification, and determinism:

```text
================================================================================
           ZYCUS AI SUPPORT AGENT - EVALUATION HARNESS REPORT           
================================================================================
 Timestamp:           2026-08-26T10:56:15Z
 LLM Inference Mode:  OFFLINE DETERMINISTIC (Zero-Key)
 Overall Pass Rate:   100.0% (12/12 passed)
 Quality Score:       1.000 / 1.000
 Task 1 Triage Score: 1.000 / 1.000
 Task 2 Health Score: 1.000 / 1.000
--------------------------------------------------------------------------------
ID           | Task                   | Status | Score  | Test Case Name
--------------------------------------------------------------------------------
T1-CASE-01   | Task 1: Ticket Triage  | PASS   | 1.00   | Critical SSO Org-Wide Outage
T1-CASE-02   | Task 1: Ticket Triage  | PASS   | 1.00   | DataBridge ETL Timeout Blocker
T1-CASE-03   | Task 1: Ticket Triage  | PASS   | 1.00   | WorkflowEngine Stuck Approvals
T1-CASE-04   | Task 1: Ticket Triage  | PASS   | 1.00   | CloudSync KMS Permission Setup
T1-CASE-05   | Task 1: Ticket Triage  | PASS   | 1.00   | Billing Overage & Credit Memo
T1-CASE-06   | Task 1: Ticket Triage  | PASS   | 1.00   | Adversarial: Ambiguous / Incomplete Context
T2-CASE-01   | Task 2: Account Health | PASS   | 1.00   | Nexus Energy (High Churn & Escalation Risk)
T2-CASE-02   | Task 2: Account Health | PASS   | 1.00   | Apex Healthcare (Repeated Workflow Blockers)
T2-CASE-03   | Task 2: Account Health | PASS   | 1.00   | Acme Global (Healthy Enterprise Account)
T2-CASE-04   | Task 2: Account Health | PASS   | 1.00   | BlueWave Telecom (Growth Tier Account)
T2-CASE-05   | Task 2: Account Health | PASS   | 1.00   | Adversarial: Zero Tickets in Last 90 Days
T2-CASE-06   | Task 2: Account Health | PASS   | 1.00   | Adversarial: Conflicting Sentiment Account
================================================================================
```

---

## 7. Project Structure

```text
ZYCUS-AI-SUPPORT-AGENT/
│
├── data/
│   ├── accounts.json                         # 50 synthetic enterprise accounts
│   ├── tickets.json                          # 500 synthetic support tickets
│   └── knowledge-base/                       # 9 technical product guides
│       ├── billing/billing-and-plans.md
│       ├── onboarding/onboarding-guide.md
│       ├── products/
│       │   ├── analyticshub.md
│       │   ├── cloudsync.md
│       │   ├── databridge-pro.md
│       │   ├── securevault.md
│       │   └── workflowengine.md
│       └── troubleshooting/
│           ├── authentication-sso.md
│           └── performance-and-integrations.md
│
├── src/
│   ├── __init__.py
│   ├── config.py                             # Centralized settings & paths
│   ├── llm.py                                # Unified LLM client abstraction
│   ├── data_loader.py                        # Account, ticket & KB loaders
│   ├── retrieval.py                          # BM25 knowledge base retrieval engine
│   ├── utils/
│   │   ├── __init__.py
│   │   └── helpers.py                        # Date math, quote verification, text sanitization
│   ├── triage/
│   │   ├── __init__.py
│   │   ├── agent.py                          # Task 1 Triage Agent
│   │   ├── prompts.py                        # Triage system prompt (v1)
│   │   └── schemas.py                        # Pydantic structured output models
│   └── account_health/
│       ├── __init__.py
│       ├── summarizer.py                     # Task 2 TAM Account Health Summarizer
│       ├── prompts.py                        # Account Health system prompt (v1)
│       └── schemas.py                        # Pydantic brief & risk flag models
│
├── evals/
│   ├── __init__.py
│   ├── test_cases.json                       # 12 standard & adversarial test cases
│   ├── test_triage.py                        # Task 1 evaluation module
│   ├── test_account_health.py                # Task 2 evaluation module
│   └── eval_runner.py                        # CLI evaluation runner
│
├── tests/
│   ├── test_data_loader.py                   # Data loader unit tests
│   ├── test_retrieval.py                     # KB retrieval unit tests
│   ├── test_triage_agent.py                  # Task 1 triage unit tests
│   └── test_account_health.py                # Task 2 account health unit tests
│
├── .github/workflows/
│   └── eval.yml                              # GitHub Actions CI workflow
├── app.py                                    # Streamlit Web Application
├── requirements.txt                          # Minimal, verified dependencies
├── .env.example                              # Environment template
├── .gitignore                                # Git ignore rules
├── DATA_SCHEMA.md                            # Comprehensive dataset schema
├── DESIGN.md                                 # Technical design note (~600 words)
├── eval_report.json                          # Exported evaluation report
└── README.md                                 # Complete documentation
```

---

## 8. Design Rationale

- **Deterministic Evaluation & Offline Capability:** AI systems in enterprise support must be reliably verifiable even during network partition or in secure air-gapped evaluation environments. The abstraction in `src/llm.py` provides high-fidelity deterministic responses when API keys are absent, while seamlessly switching to live LLM generation when configured.
- **Quote Veracity Protection:** Risk flags without direct proof undermine TAM credibility. By implementing programmatic substring verification on every LLM-generated quote, we guarantee zero quote hallucination.
- **Fast, Dependency-Free Retrieval:** BM25 Okapi over Markdown headers and sections provides deterministic, low-latency search without requiring heavy external vector database daemons.

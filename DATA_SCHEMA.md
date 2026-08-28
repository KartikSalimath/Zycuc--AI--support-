# Zycus AI Support Agent - Data Schema Specification

This document defines the schema, types, and constraints for the Zycus support datasets and knowledge base assets.

---

## 1. Accounts Dataset (`data/accounts.json`)

Contains 50 synthetic enterprise customer account profiles.

### Fields

| Field Name | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `account_id` | `string` | Unique identifier formatted as `ACC-XXX` | `"ACC-001"` |
| `company_name` | `string` | Enterprise customer legal entity name | `"Global Logistics Corp"` |
| `tier` | `string` | Customer subscription tier (`"Enterprise"`, `"Strategic"`, `"Growth"`, `"Standard"`) | `"Enterprise"` |
| `industry` | `string` | Market sector (`"Manufacturing"`, `"Financial Services"`, `"Healthcare"`, `"Retail"`, `"Technology"`, `"Energy"`) | `"Financial Services"` |
| `contract_start_date` | `string` | ISO 8601 Date (`YYYY-MM-DD`) | `"2024-01-15"` |
| `renewal_date` | `string` | ISO 8601 Date (`YYYY-MM-DD`) | `"2026-12-31"` |
| `arr_usd` | `number` | Annual Recurring Revenue in USD | `350000` |
| `assigned_tam` | `string` | Assigned Technical Account Manager | `"Sarah Jenkins"` |
| `assigned_csm` | `string` | Assigned Customer Success Manager | `"David Ross"` |
| `products_licensed` | `list[string]` | Licensed Zycus product suite modules | `["AnalyticsHub", "CloudSync", "SecureVault"]` |
| `health_score` | `integer` | Baseline account health index (0 to 100) | `82` |
| `primary_contact` | `object` | Main business and technical liaison details (`name`, `email`, `role`) | `{"name": "Alice Chen", "email": "alice@acme.com", "role": "VP Procurement"}` |

---

## 2. Tickets Dataset (`data/tickets.json`)

Contains 500 support tickets generated over a 180-day operational period across all 50 customer accounts.

### Fields

| Field Name | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `ticket_id` | `string` | Unique identifier formatted as `TCK-XXXX` | `"TCK-1042"` |
| `account_id` | `string` | Foreign key matching `account_id` in `accounts.json` | `"ACC-002"` |
| `created_at` | `string` | ISO 8601 Timestamp (`YYYY-MM-DDTHH:MM:SSZ`) | `"2026-07-14T09:30:00Z"` |
| `updated_at` | `string` | ISO 8601 Timestamp (`YYYY-MM-DDTHH:MM:SSZ`) | `"2026-07-14T14:45:00Z"` |
| `subject` | `string` | Ticket summary / subject line | `"DataBridge Pro ETL job failing with timeout on Oracle connector"` |
| `body` | `string` | Full customer inquiry, error logs, and escalation sentiments | `"Our nightly sync job has failed 3 consecutive times with socket timeout error. This is blocking our monthly financial close."` |
| `priority` | `string` | Urgency tier (`"P1"`, `"P2"`, `"P3"`, `"P4"`) | `"P1"` |
| `status` | `string` | Lifecycle status (`"Open"`, `"In Progress"`, `"Resolved"`, `"Closed"`, `"Escalated"`) | `"Open"` |
| `product_area` | `string` | Target module (`"AnalyticsHub"`, `"CloudSync"`, `"DataBridge Pro"`, `"SecureVault"`, `"WorkflowEngine"`, `"Billing"`, `"Onboarding"`, `"Authentication/SSO"`, `"Platform"`) | `"DataBridge Pro"` |
| `issue_category` | `string` | Taxonomy classification (`"Bug"`, `"Performance"`, `"Configuration"`, `"Billing"`, `"Data Sync"`, `"Access/Permissions"`, `"Feature Request"`) | `"Data Sync"` |
| `assigned_team` | `string` | Engineering or operations team responsible for remediation | `"Data Engineering"` |
| `tags` | `list[string]` | Categorical keyword tags | `["etl", "oracle", "timeout", "critical-path"]` |
| `resolution_notes` | `string` | Documented fix or closure summary (nullable) | `"Increased connection pool keep-alive timeout."` |

---

## 3. Knowledge Base (`data/knowledge-base/`)

Structured repository of Markdown technical references and troubleshooting guides across four subdirectories:

1. **`billing/billing-and-plans.md`**: Subscription tiers, metering, overage rates, invoice reconciliation, seat license add-ons, and payment dispute SLA.
2. **`onboarding/onboarding-guide.md`**: Initial tenant setup, SAML/OIDC SSO provisioning, SCIM user directory sync, IP allowlisting, and domain verification.
3. **`products/analyticshub.md`**: Report calculation engines, scheduled export workers, dashboard cache invalidation, custom aggregation formulas, and query timeout limits.
4. **`products/cloudsync.md`**: Storage connectors (AWS S3, Azure Blob, Google Cloud Storage), bidirectional file synchronizers, rate limiting, and chunked upload retry protocols.
5. **`products/databridge-pro.md`**: High-volume ETL pipelines, JDBC/ODBC connector configurations, CDC (Change Data Capture) streaming, schema transformation rules, and batch failure recovery.
6. **`products/securevault.md`**: Hardware Security Module (HSM) key management, envelope encryption, RBAC granular access policies, audit log exports, and zero-trust credential rotation.
7. **`products/workflowengine.md`**: Multi-stage approval graphs, conditional branch routing, escalation timers, automated webhook triggers, and orphaned step recovery.
8. **`troubleshooting/authentication-sso.md`**: Okta, Microsoft Entra ID (Azure AD), PingFederate SAML 2.0 configuration, certificate rotation, clock skew mitigation, and audience restriction mismatch errors.
9. **`troubleshooting/performance-and-integrations.md`**: HTTP 504 Gateway Timeouts, 429 Rate Limiting quotas, connection pool exhaustion, webhook backoff retries, and high concurrency bottlenecks.

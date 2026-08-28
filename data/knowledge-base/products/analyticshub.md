# Zycus Knowledge Base: AnalyticsHub Product Guide

## Overview
AnalyticsHub is the enterprise reporting and business intelligence suite for Zycus procurement spend, supplier performance, contract compliance, and savings forecasting.

## Core Architecture & Data Refresh
- **Data Ingestion Schedule**: Transactional data from WorkflowEngine and DataBridge is aggregated into columnar reporting stores every 15 minutes.
- **Reporting Engine Timeouts**: Ad-hoc dashboard queries have a strict 60-second execution threshold. Queries spanning over 5 million line items require pre-aggregated summary cubes.
- **Cache Invalidation**: Reports update cache automatically on new batch arrival or can be forcefully purged via `POST /api/v2/analytics/cache/invalidate`.

## Common Issues & Troubleshooting
1. **Report Export Failures (PDF / Excel)**:
   - **Symptom**: Export worker hangs with `WorkerTimeoutException (code: AH-504)`.
   - **Root Cause**: Memory limit exceeded when exporting tabular datasets larger than 100,000 rows without pagination.
   - **Remediation**: Advise customer to use the asynchronous CSV streaming export API or apply date range filters.
2. **Dashboard Metric Discrepancies**:
   - **Symptom**: Spend totals in AnalyticsHub do not match source ERP ledger totals.
   - **Root Cause**: Currency conversion rate table missing latest FX feed for specified date range, defaulting to 1.0 parity.
   - **Remediation**: Check System Admin -> Currency Exchange Rates -> Trigger Manual FX Sync.
3. **Scheduled Report Email Delivery Failures**:
   - **Symptom**: Scheduled daily briefing emails not arriving at recipient mailboxes.
   - **Root Cause**: Customer SMTP relay rate limit or SPF/DKIM validation rejection by customer spam filter.

## Team Routing & Priority
- Complex formula calculation bugs, aggregation discrepancies, and query timeouts route to **Data & Analytics Engineering**.
- P1 criteria: System-wide failure of AnalyticsHub dashboards preventing executive board or regulatory spend compliance reporting.

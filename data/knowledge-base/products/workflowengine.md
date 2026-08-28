# Zycus Knowledge Base: WorkflowEngine Guide

## Overview
WorkflowEngine powers the automation of requisition approvals, purchase order dispatches, contract lifecycles, and supplier risk reviews using directed acyclic graph (DAG) execution models.

## Workflow Concepts & Execution
- **Approval Hierarchies**: Sequential, parallel, and consensus approval rules based on purchase order dollar thresholds, department codes, and cost centers.
- **Escalation Rules**: Configurable timeouts (e.g. 48 hours). If an approver is inactive, the workflow automatically reassigns to a designated backup manager.
- **Webhook Triggers**: External systems trigger workflows via `POST /api/v1/workflows/instances/start` with payload schema validation.

## Known Issues & Troubleshooting
1. **`WFE-ERR-200: Orphaned / Stuck Approval Node`**:
   - **Symptom**: Requisition stuck in `Pending Approval` despite all assigned approvers having completed approvals.
   - **Root Cause**: An approver was deactivated in SCIM/SSO while an approval was pending, causing a null pointer in the next-hop evaluator.
   - **Resolution**: System administrator can use the Admin Workflow Console -> "Reroute Active Step" to assign an alternate approver or invoke `POST /api/v1/workflows/{id}/re-evaluate`.
2. **`WFE-ERR-408: Webhook Dispatch Timeout`**:
   - **Symptom**: Outbound webhook to customer ERP fails with `HTTP 504 Gateway Timeout`.
   - **Resolution**: WorkflowEngine implements 5 exponential backoff retries over 30 minutes. If persistent, verify target ERP endpoint health.
3. **`WFE-ERR-500: Circular Dependency in Workflow Rule Definition`**:
   - **Symptom**: Workflow configuration publish fails with `Circular graph loop detected between step A and step C`.
   - **Resolution**: Inspect workflow branching rules and remove circular fallback routes.

## Routing & Priority
- Workflow logic issues, stuck instances, and configuration queries route to **Workflow & Platform Engineering**.
- P1 criteria: Critical purchase orders or contract approval freezes blocking urgent operational procurement during quarter-end.

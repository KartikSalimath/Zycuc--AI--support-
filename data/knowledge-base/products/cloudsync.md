# Zycus Knowledge Base: CloudSync Product Guide

## Overview
CloudSync provides high-throughput, secure bidirectional synchronization between Zycus file repositories and enterprise cloud object stores including Amazon Web Services S3, Microsoft Azure Blob Storage, and Google Cloud Storage (GCS).

## Supported Connectors & Protocol Configuration
- **AWS S3**: IAM Role ARN with AssumeRole policy or Access Key ID / Secret Access Key. Supports SSE-S3, SSE-KMS, and customer-managed keys (CMK).
- **Azure Blob Storage**: Shared Access Signature (SAS) tokens or Entra Managed Identities. Requires `Storage Blob Data Contributor` role.
- **Google Cloud Storage**: Service Account JSON Key with `Storage Object Admin` permissions.

## Known Error Codes & Resolutions
1. **`CS-403: Invalid KMS Key ARN or Decryption Permission Denied`**:
   - **Root Cause**: The IAM role assumed by CloudSync does not have `kms:Decrypt` and `kms:GenerateDataKey` permissions on the customer KMS key.
   - **Resolution**: Customer AWS administrator must update KMS key policy to include Zycus tenant principal ARN.
2. **`CS-429: Cloud Storage Rate Limit Exceeded (ThrottlingException)`**:
   - **Root Cause**: Batch synchronization job exceeding bucket IOPS limits or burst request quotas.
   - **Resolution**: Enable exponential backoff retry in CloudSync settings (default base 200ms, max 5 retries, max backoff 10s) or partition target prefixes.
3. **`CS-500: Multipart Upload Part Checksum Mismatch`**:
   - **Root Cause**: Transient network jitter during high-volume multi-part upload of files exceeding 500 MB.
   - **Resolution**: CloudSync automatically attempts 3 sub-part retries. Check firewall packet inspection appliances if failures persist.

## Operational Routing
- Routing: File sync failures, cloud permission errors, and connector bugs route to **Cloud Infrastructure & Integrations Team**.
- Urgency: P1 if cloud synchronization failure halts downstream ERP ingest or contract signing pipelines.

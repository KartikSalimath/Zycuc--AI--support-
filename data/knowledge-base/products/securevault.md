# Zycus Knowledge Base: SecureVault Security & Key Management

## Overview
SecureVault provides defense-in-depth cryptographic security, Hardware Security Module (HSM) backed key management, zero-knowledge secret storage, granular Role-Based Access Control (RBAC), and immutable audit logging for the Zycus platform.

## Key Management & Envelope Encryption
- **Master Keys**: FIPS 140-2 Level 3 validated HSMs manage tenant master keys (TMKs).
- **Data Encryption Keys (DEKs)**: Unique DEKs generated per document and encrypted using TMKs (Envelope Encryption, AES-256-GCM).
- **Customer Managed Encryption Keys (CMEK / BYOK)**: Enterprise customers can integrate AWS KMS, Azure Key Vault, or HashiCorp Vault.
- **Key Rotation**: Automated 90-day rotation policies or manual on-demand rotation via SecureVault Console.

## Common Security Incidents & Solutions
1. **`SV-ERR-301: Cryptographic Envelope Decryption Failure`**:
   - **Symptom**: Document retrieval in Zycus returns `500 Decryption Error` or `Key Not Found`.
   - **Root Cause**: The customer KMS key was disabled, deleted, or network routing between Zycus and customer Key Vault timed out.
   - **Resolution**: Verify customer KMS key state is `Enabled` and audit key policy access grants.
2. **`SV-AUTH-403: Granular RBAC Permission Block`**:
   - **Symptom**: User receives `Access Denied: Missing Permission [contract.view.confidential]`.
   - **Resolution**: Check user group membership in Admin Center -> Security -> Role Hierarchy. Ensure appropriate clearance tags are granted.
3. **Audit Log Export Delays**:
   - **Symptom**: SIEM integration (Splunk, Datadog) not receiving Syslog/CEF event streams.
   - **Resolution**: Verify TLS 1.3 mutual authentication certificates and IP egress allowlists.

## Operational Routing
- Security incidents, key management issues, and access permission breaches route directly to **Security Engineering & Compliance (Tier 3)**.
- Urgency: P1 if key failure blocks platform-wide data decryption or unauthorized privilege escalation is suspected.

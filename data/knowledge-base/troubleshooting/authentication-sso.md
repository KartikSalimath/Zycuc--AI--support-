# Zycus Knowledge Base: Authentication, SAML 2.0 & SSO Troubleshooting

## Overview
Zycus enterprise single sign-on (SSO) supports SAML 2.0 and OpenID Connect (OIDC) protocols for federated identity verification with corporate identity providers (IdPs).

## Supported Identity Providers
- Okta
- Microsoft Entra ID (Azure AD)
- PingFederate / PingOne
- Google Workspace Enterprise
- OneLogin / CyberArk

## Common SAML 2.0 Authentication Errors
1. **`SSO-ERR-101: SAML Response Signature Verification Failed / Certificate Expired`**:
   - **Symptom**: Users receive "401 Unauthorized: Invalid SAML Signature" upon IdP redirection.
   - **Root Cause**: The X.509 signing certificate in the customer IdP metadata has expired or does not match the active certificate configured in Zycus Admin Console.
   - **Resolution**:
     - Customer IdP admin must generate/export the renewed X.509 signing certificate (.pem or .cer).
     - Navigate to Zycus Admin -> SSO Configuration -> Certificates -> Upload New Public Key.
     - Ensure the certificate thumbprint matches between IdP and Zycus.
2. **`SSO-ERR-102: Clock Skew / SAML Assertion Not Valid Yet / Expired`**:
   - **Symptom**: `SAMLAssertionException: IssueInstant is in the future or NotOnOrAfter condition exceeded`.
   - **Root Cause**: Server time divergence between customer IdP and Zycus servers exceeding allowable threshold.
   - **Resolution**: Zycus allows a default 180-second clock skew tolerance. Check NTP synchronization on customer IdP or adjust tolerance under SSO Advanced Settings.
3. **`SSO-ERR-103: Audience Restriction Mismatch / Entity ID Error`**:
   - **Symptom**: `Audience URI 'https://custom.zycus.com' does not match configured EntityID 'https://auth.zycus.com/sp'`.
   - **Resolution**: Ensure the IdP Audience URI / SP Entity ID is configured as `https://<tenant>.zycus.net/saml/metadata`.
4. **`SSO-ERR-104: NameID / Subject Identifier Missing`**:
   - **Symptom**: `NameID attribute is null in SAML response`.
   - **Resolution**: Verify IdP attribute statement sends `nameID` formatted as `urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress`.

## Responder Team & Urgency
- Single user lockout: P3 -> **Tier 1 / Tier 2 Support**.
- Organization-wide SSO outage (all users blocked from logging in): **P1 Urgent** -> **Authentication & Identity Engineering / Security Team**.

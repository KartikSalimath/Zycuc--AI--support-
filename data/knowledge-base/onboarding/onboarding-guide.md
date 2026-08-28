# Zycus Knowledge Base: Enterprise Onboarding Guide

## Overview
The onboarding workflow guides enterprise tenants through initial provisioning, identity federation, security compliance checks, and core pipeline configuration.

## Step 1: Tenant Provisioning & Domain Verification
- New customer tenants are provisioned within an isolated multi-tenant VPC namespace or dedicated single-tenant cluster (Strategic Tier).
- Domain verification requires adding a TXT record `zycus-domain-verification=<unique_tenant_key>` to the customer's public DNS.
- Verification status refreshes every 15 minutes. Support can manually trigger DNS re-verification via the Admin Console.

## Step 2: User Provisioning via SCIM 2.0
- SCIM endpoint: `https://<tenant>.zycus.net/scim/v2/Users`
- Supported Identity Providers: Okta, Microsoft Entra ID (Azure AD), PingOne, CyberArk.
- Required attributes: `userName` (work email), `name.givenName`, `name.familyName`, `emails[type=work]`, `active`.
- SCIM sync failures typically stem from bearer token expiration (default 365 days) or attribute mapping mismatches.

## Step 3: IP Allowlisting & Firewall Egress
- Dedicated Zycus NAT Gateway egress IP addresses:
  - US East: `52.14.88.10/32`, `52.14.88.11/32`
  - EU Central: `3.120.55.20/32`, `3.120.55.21/32`
  - APAC: `13.235.101.4/32`, `13.235.101.5/32`
- Customers must allowlist these IPs on corporate firewalls and VPN gateways for DataBridge and CloudSync connectors.

## Step 4: Role Assignment & Access Governance
- Built-in roles: System Administrator, Procurement Officer, Finance Approver, Auditor (Read-Only), API Service Account.
- Custom RBAC policies can be mapped from SAML assertion groups.
- Routing: Onboarding configuration or initial provisioning inquiries should be routed to the **Onboarding & Implementation Services** team.

"""
Synthetic Dataset Generator for Zycus AI Support Agent.
Generates:
  - 50 enterprise accounts (data/accounts.json)
  - 500 support tickets (data/tickets.json)
Ensuring realistic schemas, dates across 180 days, genuine enterprise scenarios,
escalation language with direct quotes, and diverse product areas.
"""
import json
import os
import random
from datetime import datetime, timedelta

random.seed(42)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

COMPANIES = [
    ("Acme Global Logistics", "Enterprise", "Logistics & Supply Chain", 420000, 88),
    ("Nexus Energy Holdings", "Strategic", "Energy & Utilities", 850000, 45),  # High churn risk
    ("Vanguard Financial Group", "Enterprise", "Financial Services", 620000, 92),
    ("Apex Healthcare Systems", "Strategic", "Healthcare & Life Sciences", 780000, 58), # Repeated issues
    ("Starlight Retail Corp", "Enterprise", "Retail & E-commerce", 380000, 76),
    ("Hyperion Semiconductor", "Strategic", "Technology & Hardware", 950000, 62), # Escalation risk
    ("BlueWave Telecom", "Growth", "Telecommunications", 240000, 80),
    ("Pinnacle Manufacturing", "Enterprise", "Manufacturing & Automotive", 510000, 71),
    ("Zenith BioTech", "Growth", "Biotechnology", 290000, 84),
    ("Atlas Aerospace", "Strategic", "Aerospace & Defense", 1100000, 69),
    ("Summit Financial Partners", "Growth", "Banking & Investment", 310000, 85),
    ("Beacon Pharmaceuticals", "Enterprise", "Pharmaceuticals", 490000, 77),
    ("Crestview Hospitality Group", "Standard", "Hospitality & Leisure", 150000, 89),
    ("Ironclad Heavy Industries", "Enterprise", "Heavy Machinery", 460000, 73),
    ("Novus Media & Entertainment", "Standard", "Media & Publishing", 120000, 91),
    ("Quantum Software Labs", "Growth", "Software & Cloud Services", 270000, 83),
    ("Solaris Clean Energy", "Growth", "Renewables & Solar", 230000, 86),
    ("OmniCorp Global Retail", "Enterprise", "Retail & CPG", 540000, 64),
    ("Synergy Chemical Corp", "Enterprise", "Chemicals & Materials", 430000, 79),
    ("Vortex Automotive Systems", "Strategic", "Automotive Parts", 720000, 67),
    ("Aegis Cyber Defense", "Growth", "Cybersecurity", 340000, 88),
    ("Pacific Maritime Fleet", "Standard", "Maritime Transportation", 160000, 90),
    ("Terra Agriculture Group", "Enterprise", "AgTech & Commodities", 390000, 75),
    ("Horizon Consumer Goods", "Growth", "Consumer Packaged Goods", 260000, 82),
    ("Silverline Capital", "Standard", "Asset Management", 180000, 95),  # 0 recent tickets in 90d (Adversarial test)
    ("Aura Beauty & Cosmetics", "Growth", "Luxury Retail", 220000, 81),
    ("Falcon Logistics Express", "Enterprise", "Freight & Distribution", 480000, 72),
    ("NorthStar Mining Corp", "Enterprise", "Mining & Metals", 410000, 78),
    ("Cascade Water Technologies", "Standard", "Environmental Services", 140000, 87),
    ("Polaris Media Network", "Growth", "Digital Streaming", 250000, 60), # Conflicting signals
    ("Keystone Construction Group", "Enterprise", "Construction & Engineering", 440000, 74),
    ("Metropolitan Health Trust", "Enterprise", "Hospital Networks", 530000, 68),
    ("Velocity Dynamics", "Growth", "Robotics & Automation", 320000, 85),
    ("Evergreen Timber & Paper", "Standard", "Forestry Products", 130000, 88),
    ("Paramount Insurance Co", "Enterprise", "Insurance Services", 590000, 70),
    ("Alpha Robotics Inc", "Growth", "Industrial Automation", 280000, 83),
    ("Olympus Food & Beverage", "Enterprise", "Food Manufacturing", 470000, 79),
    ("Sterling Legal Partners", "Standard", "Legal Services", 170000, 93),
    ("Frontier Communications", "Growth", "Broadband Networks", 300000, 81),
    ("Sapphire Semiconductor", "Enterprise", "Microchip Design", 560000, 66),
    ("Dynamic Packaging Corp", "Standard", "Packaging Materials", 150000, 86),
    ("Triton Oil & Gas", "Strategic", "Petroleum Refining", 880000, 59),
    ("Prime Health Alliance", "Enterprise", "Clinical Research", 520000, 74),
    ("Bravura Entertainment", "Standard", "Gaming & Media", 140000, 90),
    ("Precision Instruments Ltd", "Growth", "Medical Devices", 330000, 84),
    ("Unified Freight Systems", "Enterprise", "Supply Chain Systems", 460000, 71),
    ("Redwood Cloud Solutions", "Growth", "Enterprise SaaS", 290000, 87),
    ("Golden Gate Logistics", "Standard", "Port Operations", 160000, 89),
    ("Stratos Aerospace Tech", "Strategic", "Avionics Systems", 790000, 63),
    ("Zenith Industrial Solutions", "Enterprise", "Factory Infrastructure", 450000, 75)
]

TAMS = ["Sarah Jenkins", "Michael Chang", "Elena Rostova", "Marcus Vance", "Priya Sharma"]
CSMS = ["David Ross", "Rachel Green", "James Wilson", "Ananya Patel", "Carlos Mendoza"]
ALL_PRODUCTS = ["AnalyticsHub", "CloudSync", "DataBridge Pro", "SecureVault", "WorkflowEngine"]

def generate_accounts():
    accounts = []
    base_date = datetime(2024, 1, 15)
    for idx, (name, tier, industry, arr, health) in enumerate(COMPANIES):
        acc_id = f"ACC-{idx+1:03d}"
        contract_start = (base_date + timedelta(days=idx*12)).strftime("%Y-%m-%d")
        renewal_date = (datetime(2026, 10, 1) + timedelta(days=idx*8)).strftime("%Y-%m-%d")
        
        # Product distribution based on tier
        if tier == "Strategic":
            products = ALL_PRODUCTS
        elif tier == "Enterprise":
            products = random.sample(ALL_PRODUCTS, k=4)
        elif tier == "Growth":
            products = random.sample(ALL_PRODUCTS, k=3)
        else:
            products = random.sample(ALL_PRODUCTS, k=2)
            
        contact_first = ["Alice", "Bob", "Catherine", "Daniel", "Eva", "Frank", "Grace", "Henry"][idx % 8]
        contact_last = ["Miller", "Davis", "Taylor", "Anderson", "Thomas", "Jackson", "White", "Harris"][idx % 8]
        
        accounts.append({
            "account_id": acc_id,
            "company_name": name,
            "tier": tier,
            "industry": industry,
            "contract_start_date": contract_start,
            "renewal_date": renewal_date,
            "arr_usd": arr,
            "assigned_tam": TAMS[idx % len(TAMS)],
            "assigned_csm": CSMS[idx % len(CSMS)],
            "products_licensed": sorted(products),
            "health_score": health,
            "primary_contact": {
                "name": f"{contact_first} {contact_last}",
                "email": f"{contact_first.lower()}.{contact_last.lower()}@{name.lower().replace(' ', '').replace('&', '').replace('.', '')[:12]}.com",
                "role": "VP Procurement & Technology" if idx % 2 == 0 else "Director of Enterprise Systems"
            }
        })
    return accounts

# Base templates for realistic tickets
SCENARIOS = [
    # DataBridge Pro
    {
        "product_area": "DataBridge Pro",
        "issue_category": "Data Sync",
        "priority": "P1",
        "assigned_team": "Data Engineering",
        "tags": ["etl", "timeout", "oracle", "financial-close"],
        "subject_templates": [
            "DataBridge Pro ETL job failing with socket timeout on {db} connector",
            "CRITICAL: Nightly batch sync broken - {db} connection pool exhausted",
            "Urgent: DataBridge pipeline failure blocking financial close"
        ],
        "body_templates": [
            "Our nightly ETL pipeline has failed for 3 consecutive execution cycles with error 'java.net.SocketTimeoutException: Read timed out'. We have been waiting for a resolution for several days and this is directly impacting our month-end financial reporting close. If this is not resolved today we will be forced to escalate to executive leadership.",
            "The DataBridge Pro sync to our {db} instance keeps crashing mid-run. We are seeing massive data drift between our ERP and Zycus. 'Our operations are completely stalled because purchase orders are not transferring.' Please prioritize immediately.",
            "Pipeline DBP-SYNC-09 failed with code DBP-ETL-101. 'We cannot continue business operations without this data flow functioning properly.' We need an emergency fix right now."
        ]
    },
    {
        "product_area": "DataBridge Pro",
        "issue_category": "Configuration",
        "priority": "P3",
        "assigned_team": "Tier 2 Integration Support",
        "tags": ["mapping", "schema", "csv"],
        "subject_templates": [
            "Assistance needed with field mapping transformation rules in DataBridge Pro",
            "How to configure COALESCE default values for null fields in ETL mapper",
            "Question on DataBridge batch size parameter tuning"
        ],
        "body_templates": [
            "We are setting up a new vendor table ingestion and need guidance on mapping null values in the decimal column. Getting DBP-SCHEMA-204 error. Could you provide the recommended transform formula?",
            "Can you help us clarify the optimal fetch batch size setting for a table with 250k rows? Currently set at 10,000.",
            "We noticed minor latency in the midday transform stage. We would like to optimize our schema transformation mappings."
        ]
    },
    # Authentication / SSO
    {
        "product_area": "Authentication/SSO",
        "issue_category": "Access/Permissions",
        "priority": "P1",
        "assigned_team": "Authentication & Identity Engineering",
        "tags": ["sso", "saml", "okta", "lockout"],
        "subject_templates": [
            "CRITICAL: Organization-wide SSO lockout following certificate rotation in {idp}",
            "URGENT: All users receiving 401 SAML Signature Verification Failed",
            "EMERGENCY: Complete login outage for all employees via {idp} SSO"
        ],
        "body_templates": [
            "Following our scheduled certificate update in {idp}, none of our 1,200 employees can log in to Zycus. Error message: '401 Unauthorized: Invalid SAML Signature'. 'This complete login lockout is unacceptable during our peak procurement week and constitutes a critical breach of our SLA.' Fix this immediately.",
            "All procurement officers are blocked from accessing the system. We see error SSO-ERR-101 in the authentication log. 'If this outage isn't resolved by tomorrow we will be forced to reconsider our contract renewal.'",
            "SAML authentication broke across the entire organization this morning. 'Our executive team has been notified and we require an immediate war room call with your engineering leads.'"
        ]
    },
    {
        "product_area": "Authentication/SSO",
        "issue_category": "Configuration",
        "priority": "P2",
        "assigned_team": "Tier 2 Support",
        "tags": ["sso", "clock-skew", "entra"],
        "subject_templates": [
            "Intermittent SSO login failures with SAMLAssertionException clock skew",
            "New department users receiving Audience Restriction Mismatch error",
            "SCIM user sync provisioning failing for newly onboarded staff"
        ],
        "body_templates": [
            "Some users in our European division are getting SSO-ERR-102 'IssueInstant is in the future'. It seems our IdP server time has a slight delta. Can you increase the allowed clock skew tolerance in our tenant?",
            "When users from our newly acquired subsidiary attempt login, they get SSO-ERR-103 EntityID mismatch. Please review our metadata configuration.",
            "SCIM 2.0 provisioning token appears to have expired. We need to regenerate the bearer token for Microsoft Entra ID sync."
        ]
    },
    # SecureVault
    {
        "product_area": "SecureVault",
        "issue_category": "Access/Permissions",
        "priority": "P1",
        "assigned_team": "Security Engineering & Compliance",
        "tags": ["security", "kms", "decryption", "vault"],
        "subject_templates": [
            "CRITICAL: SecureVault envelope decryption failure blocking contract downloads",
            "URGENT: SV-ERR-301 Cryptographic Envelope Decryption Error across tenant",
            "Security Alert: Customer KMS key connectivity timeout in SecureVault"
        ],
        "body_templates": [
            "Our legal team cannot access or download executed supplier agreements. The system displays error 'SV-ERR-301: Cryptographic Envelope Decryption Failure'. 'This is a catastrophic blocker for our contract signing deadline today.'",
            "Decryption of encrypted contract attachments is failing. We checked our AWS KMS key and confirmed permissions are active. 'Repeated unresponsiveness from your support team on security tickets is putting our relationship at severe risk.'",
            "Audit log export streams to our SIEM have stopped delivering. Error shows TLS mutual auth handshake failure in SecureVault."
        ]
    },
    # WorkflowEngine
    {
        "product_area": "WorkflowEngine",
        "issue_category": "Bug",
        "priority": "P2",
        "assigned_team": "Workflow & Platform Engineering",
        "tags": ["workflow", "approval", "stuck-state", "dag"],
        "subject_templates": [
            "Requisition approvals stuck in Pending Approval state despite manager sign-off",
            "WorkflowEngine WFE-ERR-200: Orphaned approval node after user deactivation",
            "Outbound approval webhook to SAP failing with HTTP 504 Gateway Timeout"
        ],
        "body_templates": [
            "Multiple purchase orders exceeding $50k are stuck in 'Pending Approval' status even though all department heads have approved. System throws WFE-ERR-200. 'We have open supplier orders that are delayed by over 48 hours due to this recurring glitch.'",
            "An approver who left the company had 4 active approval tasks. Now the entire approval chain is frozen. Please assist in re-evaluating the next hop.",
            "Outbound webhook triggers to our ERP are timing out. We need to verify if the exponential retry logic is properly firing."
        ]
    },
    # AnalyticsHub
    {
        "product_area": "AnalyticsHub",
        "issue_category": "Performance",
        "priority": "P2",
        "assigned_team": "Data & Analytics Engineering",
        "tags": ["analytics", "report", "timeout", "export"],
        "subject_templates": [
            "AnalyticsHub dashboard export timing out with WorkerTimeoutException AH-504",
            "Spend totals in AnalyticsHub quarterly report mismatch ERP source ledger",
            "Scheduled executive spend briefing email not delivering to distribution list"
        ],
        "body_templates": [
            "When trying to export our Q2 spend analysis report (approx 120k rows) to Excel, the worker hangs and fails with AH-504. 'Our leadership review meeting is tomorrow and we cannot generate our core procurement reports.'",
            "The currency conversion in AnalyticsHub seems stuck on 1.0 parity for EUR/USD transactions. Please check if the daily FX feed sync failed.",
            "Scheduled daily report dispatch failed to send this morning. Can you check if the SMTP relay hit rate limits?"
        ]
    },
    # CloudSync
    {
        "product_area": "CloudSync",
        "issue_category": "Bug",
        "priority": "P3",
        "assigned_team": "Cloud Infrastructure & Integrations Team",
        "tags": ["cloudsync", "s3", "azure", "rate-limit"],
        "subject_templates": [
            "CloudSync S3 connector throwing CS-403 KMS Decryption Permission Denied",
            "Rate limiting throttling (CS-429) during bulk document repository synchronization",
            "Multipart upload checksum mismatch on files larger than 1 GB"
        ],
        "body_templates": [
            "We configured a new S3 bucket with custom SSE-KMS and CloudSync fails with CS-403. We need confirmation of the exact IAM Role ARN Zycus uses to update our KMS policy.",
            "During our initial historical document migration, we are hitting CS-429 rate limit errors. Can we adjust the exponential backoff parameters?",
            "Upload of large PDF supplier catalogs (1.2 GB) failed with CS-500 checksum error. Requesting guidance on chunked upload settings."
        ]
    },
    # Billing
    {
        "product_area": "Billing",
        "issue_category": "Billing",
        "priority": "P4",
        "assigned_team": "Billing Operations",
        "tags": ["billing", "invoice", "seats", "overage"],
        "subject_templates": [
            "Clarification request on monthly DataBridge Pro data transfer overage charges",
            "Request for updated invoice with updated corporate billing entity address",
            "Inquiry regarding seat license add-on pricing for Q4 expansion"
        ],
        "body_templates": [
            "We received invoice INV-2026-889 with an overage charge for 150 GB on DataBridge. We believe our contract includes 500 GB. Could Billing Operations please review and issue a credit memo if verified?",
            "Our company has updated its legal name and tax registration number. Please re-issue the recent annual subscription invoice with the updated details.",
            "We are planning to add 35 additional procurement seats next month. Could you provide a formal quote based on our Enterprise tier volume discount?"
        ]
    },
    # Onboarding
    {
        "product_area": "Onboarding",
        "issue_category": "Configuration",
        "priority": "P3",
        "assigned_team": "Onboarding & Implementation Services",
        "tags": ["onboarding", "dns", "domain", "provisioning"],
        "subject_templates": [
            "DNS domain verification TXT record validation pending for secondary domain",
            "Request for dedicated NAT Gateway egress IP list for corporate firewall setup",
            "Assistance with initial role and permission hierarchy mapping for new division"
        ],
        "body_templates": [
            "We added the TXT record zycus-domain-verification to our DNS 2 hours ago but the Admin Console still shows 'Pending Verification'. Could support manually trigger DNS re-verification?",
            "Our network security team requires the exact egress IP addresses for Zycus US East region to allowlist on our firewall before we can test the DataBridge connector.",
            "We are configuring roles for our 50 new buyers. Can we get best-practice guidance on mapping SAML group claims to the built-in Procurement Officer role?"
        ]
    }
]

DATABASES = ["Oracle 19c", "SAP HANA", "PostgreSQL", "Microsoft SQL Server", "Snowflake"]
IDPS = ["Okta", "Microsoft Entra ID", "PingFederate", "OneLogin"]

def generate_tickets(accounts):
    tickets = []
    t_id_counter = 1001
    
    # Reference date is August 25, 2026
    ref_date = datetime(2026, 8, 25, 14, 0, 0)
    
    # Pre-defined ticket counts per account to ensure good distribution:
    # ACC-002 (Nexus Energy): 24 tickets (high churn risk, multiple P1/P2 issues in last 90 days)
    # ACC-004 (Apex Healthcare): 18 tickets (frequent escalations)
    # ACC-006 (Hyperion Semi): 16 tickets (high severity)
    # ACC-025 (Silverline Capital): 0 tickets in last 90 days (adversarial test case)
    # ACC-030 (Polaris Media): 12 tickets (conflicting sentiment)
    # Others: distributed between 6 and 14 tickets
    
    for acc in accounts:
        acc_id = acc["account_id"]
        
        if acc_id == "ACC-025":
            # Only tickets older than 120 days ago
            count = 4
            days_range = (120, 175)
        elif acc_id == "ACC-002":
            count = 24
            days_range = (1, 170)
        elif acc_id == "ACC-004":
            count = 18
            days_range = (2, 170)
        elif acc_id == "ACC-006":
            count = 16
            days_range = (3, 170)
        elif acc_id == "ACC-030":
            count = 12
            days_range = (4, 160)
        else:
            count = random.randint(8, 12)
            days_range = (1, 175)
            
        for _ in range(count):
            scenario = random.choice(SCENARIOS)
            
            # Bias ACC-002 and ACC-004 towards critical scenarios
            if acc_id in ["ACC-002", "ACC-004", "ACC-006"] and random.random() < 0.5:
                # Pick P1 or P2 scenario
                scenario = random.choice([s for s in SCENARIOS if s["priority"] in ["P1", "P2"]])
                
            db_choice = random.choice(DATABASES)
            idp_choice = random.choice(IDPS)
            
            subj_template = random.choice(scenario["subject_templates"])
            body_template = random.choice(scenario["body_templates"])
            
            subject = subj_template.replace("{db}", db_choice).replace("{idp}", idp_choice)
            body = body_template.replace("{db}", db_choice).replace("{idp}", idp_choice)
            
            days_ago = random.randint(days_range[0], days_range[1])
            hours_ago = random.randint(0, 23)
            mins_ago = random.randint(0, 59)
            
            created_dt = ref_date - timedelta(days=days_ago, hours=hours_ago, minutes=mins_ago)
            updated_dt = created_dt + timedelta(hours=random.randint(1, 48), minutes=random.randint(5, 55))
            
            # Status distribution
            if days_ago <= 7 and scenario["priority"] in ["P1", "P2"]:
                status = random.choice(["Open", "In Progress", "Escalated"])
            elif days_ago <= 30 and scenario["priority"] == "P1":
                status = random.choice(["In Progress", "Escalated", "Resolved"])
            elif days_ago > 60:
                status = random.choice(["Resolved", "Closed"])
            else:
                status = random.choice(["Open", "In Progress", "Resolved", "Closed"])
                
            resolution = None
            if status in ["Resolved", "Closed"]:
                resolution = f"Resolved according to standard runbook for {scenario['product_area']}."
                
            ticket = {
                "ticket_id": f"TCK-{t_id_counter}",
                "account_id": acc_id,
                "created_at": created_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "updated_at": updated_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "subject": subject,
                "body": body,
                "priority": scenario["priority"],
                "status": status,
                "product_area": scenario["product_area"],
                "issue_category": scenario["issue_category"],
                "assigned_team": scenario["assigned_team"],
                "tags": scenario["tags"],
                "resolution_notes": resolution
            }
            tickets.append(ticket)
            t_id_counter += 1
            
    # If tickets count is slightly off 500, adjust to exactly 500
    if len(tickets) > 500:
        tickets = tickets[:500]
    elif len(tickets) < 500:
        # Add additional distributed tickets
        while len(tickets) < 500:
            acc = random.choice(accounts)
            if acc["account_id"] == "ACC-025":
                continue
            scenario = random.choice(SCENARIOS)
            db_choice = random.choice(DATABASES)
            idp_choice = random.choice(IDPS)
            subject = random.choice(scenario["subject_templates"]).replace("{db}", db_choice).replace("{idp}", idp_choice)
            body = random.choice(scenario["body_templates"]).replace("{db}", db_choice).replace("{idp}", idp_choice)
            created_dt = ref_date - timedelta(days=random.randint(5, 85), hours=random.randint(0, 23))
            tickets.append({
                "ticket_id": f"TCK-{t_id_counter}",
                "account_id": acc["account_id"],
                "created_at": created_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "updated_at": (created_dt + timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "subject": subject,
                "body": body,
                "priority": scenario["priority"],
                "status": "Resolved",
                "product_area": scenario["product_area"],
                "issue_category": scenario["issue_category"],
                "assigned_team": scenario["assigned_team"],
                "tags": scenario["tags"],
                "resolution_notes": "Completed resolution."
            })
            t_id_counter += 1
            
    # Sort chronologically by created_at
    tickets.sort(key=lambda t: t["created_at"], reverse=True)
    return tickets

def main():
    accounts = generate_accounts()
    tickets = generate_tickets(accounts)
    
    accounts_file = os.path.join(DATA_DIR, "accounts.json")
    tickets_file = os.path.join(DATA_DIR, "tickets.json")
    
    with open(accounts_file, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2)
        
    with open(tickets_file, "w", encoding="utf-8") as f:
        json.dump(tickets, f, indent=2)
        
    print(f"Successfully generated {len(accounts)} accounts at {accounts_file}")
    print(f"Successfully generated {len(tickets)} tickets at {tickets_file}")

if __name__ == "__main__":
    main()

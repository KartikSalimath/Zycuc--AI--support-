"""
Streamlit Web Application for Zycus AI Support.
Provides a clean, intuitive interface for:
  1. Ticket Triage
  2. Account Health
  3. Evaluation
"""
import json
import streamlit as st

from src.data_loader import load_accounts, load_tickets, load_knowledge_base
from src.triage.agent import TriageAgent
from src.account_health.summarizer import AccountHealthSummarizer
from evals.eval_runner import run_all_evaluations

# Page configuration - full width layout without sidebar
st.set_page_config(
    page_title="Zycus AI Support",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for polished full-width modern SaaS layout
st.markdown("""
<style>
    /* Completely remove & hide left sidebar */
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"],
    button[data-testid="stSidebarCollapseButton"],
    section[data-testid="stSidebar"] {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
        visibility: hidden !important;
    }
    
    /* Global background & root colors */
    .stApp {
        background-color: #FAF8F5 !important;
        color: #18181B !important;
    }
    
    /* Centered full-width container (max 1440px) */
    .reportview-container .main .block-container,
    .main .block-container,
    [data-testid="stMainBlockContainer"],
    .block-container {
        max-width: 1440px !important;
        padding-left: 2.5rem !important;
        padding-right: 2.5rem !important;
        padding-top: 1.75rem !important;
        padding-bottom: 4rem !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }
    
    /* Global typography */
    html, body, [class*="css"], .stMarkdown, p, span, label, li, div {
        color: #18181B;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    
    /* Headings in Serif */
    h1, h2, h3, h4, h5, h6,
    [data-testid="stHeadingWithActionElements"] h1,
    [data-testid="stHeadingWithActionElements"] h2,
    [data-testid="stHeadingWithActionElements"] h3,
    .stSubheader {
        font-family: "Georgia", "Cambria", "Times New Roman", Times, serif !important;
        color: #111111 !important;
        font-weight: 600 !important;
        letter-spacing: -0.015em;
    }

    /* Clean header styling */
    .header-container {
        padding-bottom: 1.25rem;
        margin-bottom: 1.5rem;
        border-bottom: 1px solid #E6E1D8;
    }
    .header-title {
        font-family: "Georgia", "Cambria", "Times New Roman", Times, serif;
        font-size: 2.25rem;
        font-weight: 700;
        color: #111111;
        margin: 0;
        line-height: 1.2;
    }
    .header-subtitle {
        font-size: 1.05rem;
        color: #52525B;
        margin-top: 0.35rem;
        margin-bottom: 0;
    }
    
    /* Modern Navigation Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: transparent;
        border-bottom: 1px solid #E6E1D8;
        gap: 12px;
        padding-bottom: 0;
    }
    
    .stTabs [data-baseweb="tab"] {
        font-family: "Georgia", "Cambria", serif !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        color: #52525B !important;
        padding: 12px 24px !important;
        background-color: transparent !important;
        border: none !important;
        border-bottom: 2px solid transparent !important;
        transition: all 0.15s ease-in-out;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #111111 !important;
    }
    
    .stTabs [aria-selected="true"] {
        color: #111111 !important;
        border-bottom: 2px solid #18181B !important;
    }
    
    /* Polished SaaS Cards & Containers */
    .saas-card {
        background-color: #FFFFFF;
        border: 1px solid #E6E1D8;
        border-radius: 12px;
        padding: 24px 28px;
        margin-top: 16px;
        margin-bottom: 24px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04), 0 1px 2px rgba(0, 0, 0, 0.02);
    }
    
    .result-box {
        background-color: #FFFFFF;
        border: 1px solid #E6E1D8;
        border-radius: 10px;
        padding: 24px 28px;
        margin-top: 20px;
        margin-bottom: 24px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04), 0 1px 2px rgba(0, 0, 0, 0.02);
        color: #18181B;
    }
    
    .quote-card {
        background-color: #F8F5EE;
        border-left: 3px solid #716B61;
        padding: 14px 18px;
        margin: 12px 0;
        font-style: italic;
        color: #18181B;
        border-radius: 0 6px 6px 0;
        line-height: 1.5;
    }
    
    .risk-item {
        background: #FFFFFF;
        border: 1px solid #E6E1D8;
        border-radius: 8px;
        padding: 18px 22px;
        margin-bottom: 14px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
        color: #18181B;
    }
    
    .eval-stat-card {
        background: #FFFFFF;
        border: 1px solid #E6E1D8;
        border-radius: 8px;
        padding: 18px 20px;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
        margin-bottom: 12px;
    }
    
    /* Input elements & textareas */
    .stTextInput input,
    .stTextArea textarea,
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #18181B !important;
        border: 1px solid #D8D2C5 !important;
        border-radius: 8px !important;
        font-size: 14px !important;
    }
    
    .stTextInput input:focus,
    .stTextArea textarea:focus,
    div[data-baseweb="select"] > div:focus-within {
        border-color: #18181B !important;
        box-shadow: 0 0 0 1px #18181B !important;
    }
    
    /* Modern 3D / Raised Action Button */
    .stButton > button,
    div[data-testid="stFormSubmitButton"] > button,
    button[kind="primary"],
    button[kind="secondary"] {
        background: linear-gradient(180deg, #2D2A27 0%, #151413 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #3F3B35 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 14.5px !important;
        padding: 11px 26px !important;
        cursor: pointer !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), 0 3px 6px rgba(0, 0, 0, 0.22), 0 1px 2px rgba(0, 0, 0, 0.16) !important;
        transform: translateY(0);
        transition: all 0.15s cubic-bezier(0.4, 0, 0.2, 1) !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    .stButton > button *,
    div[data-testid="stFormSubmitButton"] > button *,
    button[kind="primary"] *,
    button[kind="secondary"] * {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    
    .stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover,
    button[kind="primary"]:hover,
    button[kind="secondary"]:hover {
        background: linear-gradient(180deg, #3A3632 0%, #201E1C 100%) !important;
        border-color: #524C44 !important;
        color: #FFFFFF !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.32), 0 6px 14px rgba(0, 0, 0, 0.28), 0 2px 4px rgba(0, 0, 0, 0.18) !important;
        transform: translateY(-2px) !important;
    }

    .stButton > button:active,
    div[data-testid="stFormSubmitButton"] > button:active,
    button[kind="primary"]:active,
    button[kind="secondary"]:active {
        background: linear-gradient(180deg, #141312 0%, #1E1C1A 100%) !important;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.4), 0 1px 2px rgba(0, 0, 0, 0.15) !important;
        transform: translateY(1px) !important;
    }
    
    /* Dividers and borders */
    hr {
        border-color: #E6E1D8 !important;
    }
    
    /* Streamlit expander */
    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E6E1D8 !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03) !important;
    }
    
    /* Captions and labels */
    .stCaption, [data-testid="stCaptionContainer"] {
        color: #716B61 !important;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_agents():
    return TriageAgent(), AccountHealthSummarizer()


@st.cache_data
def get_data():
    return load_accounts(), load_tickets(), load_knowledge_base()


triage_agent, health_summarizer = get_agents()
accounts, tickets, kb_docs = get_data()

# Clean, visually strong Main Page Header
st.markdown("""
<div class="header-container">
    <h1 class="header-title">Zycus AI Support</h1>
    <p class="header-subtitle">AI-powered ticket triage and customer account health</p>
</div>
""", unsafe_allow_html=True)

# Main Navigation Tabs (no emojis)
tab_triage, tab_health, tab_eval = st.tabs([
    "Ticket Triage",
    "Account Health",
    "Evaluation"
])

# ==============================================================================
# TAB 1: TICKET TRIAGE
# ==============================================================================
with tab_triage:
    st.subheader("Ticket Triage")
    st.write("Enter a support ticket and let the AI classify, prioritize, and route it.")

    # Account options
    acc_options = ["(None)"] + [f"{a['account_id']} - {a['company_name']}" for a in accounts]
    
    # Existing ticket options with "New / Custom Ticket" as the first option
    existing_ticket_options = ["New / Custom Ticket"] + [f"{t['ticket_id']} - {t['subject']}" for t in tickets]
    
    # Selection of existing company ticket or New / Custom Ticket
    selected_existing_ticket = st.selectbox(
        "Select ticket source (or choose New / Custom Ticket):", 
        existing_ticket_options, 
        key="company_ticket_selectbox"
    )
    
    try:
        tickets_count = len(tickets) if tickets is not None else 0
    except Exception:
        tickets_count = 0
    if tickets_count == 0:
        st.error("No company tickets were loaded from data/tickets.json. Please check that the file exists and is valid JSON.")
    else:
        sample_ids = ", ".join([t.get("ticket_id") for t in tickets[:5]])
        st.caption(f"Loaded {tickets_count} company tickets. Sample IDs: {sample_ids}")

    # Set up form defaults based on selection
    sel_ticket = None
    if selected_existing_ticket and selected_existing_ticket != "New / Custom Ticket":
        sel_id = selected_existing_ticket.split(" - ")[0]
        sel_ticket = next((t for t in tickets if t.get("ticket_id") == sel_id), None)
        if sel_ticket:
            default_sub = sel_ticket.get("subject", "")
            default_desc = sel_ticket.get("body", "")
            # Preselect account if available
            try:
                acc_label = f"{sel_ticket.get('account_id')} - " + next((a['company_name'] for a in accounts if a['account_id'] == sel_ticket.get('account_id')), sel_ticket.get('account_id'))
                acc_index = acc_options.index(acc_label)
            except Exception:
                acc_index = 0
        else:
            default_sub = ""
            default_desc = ""
            acc_index = 0
    else:
        # "New / Custom Ticket" selected
        default_sub = ""
        default_desc = ""
        acc_index = 0

    with st.form("triage_form"):
        subject_val = st.text_input(
            "Subject:", 
            value=default_sub, 
            placeholder="Enter the ticket subject (e.g. SSO authentication error, billing invoice discrepancy, custom problem)..."
        )
        desc_val = st.text_area(
            "Ticket Description:", 
            value=default_desc, 
            height=140, 
            placeholder="Enter full details, error message, steps to reproduce, or custom issue description..."
        )

        acc_val = st.selectbox("Optional Account:", acc_options, index=acc_index)

        submit_triage = st.form_submit_button("Analyze Ticket →", type="primary")
        
        # Display ticket origin info
        if sel_ticket:
            st.markdown(f"**Selected Ticket ID:** `{sel_ticket.get('ticket_id')}` *(Company Dataset)*")
            acc_meta = next((a for a in accounts if a['account_id'] == sel_ticket.get('account_id')), None)
            if acc_meta:
                st.markdown(f"**Associated Account:** {acc_meta.get('account_id')} - {acc_meta.get('company_name')}")
            else:
                st.markdown(f"**Associated Account:** {sel_ticket.get('account_id')}")
        else:
            st.markdown("**Ticket Source:** *New / Custom Submission (No company ticket ID required — Auto-generated temporary ID: `NEW-0001`)*")

    if submit_triage:
        if not subject_val.strip() and not desc_val.strip():
            st.warning("Please enter a ticket subject or description.")
        else:
            with st.spinner("Analyzing ticket..."):
                res = triage_agent.triage(subject=subject_val, body=desc_val)

            # Polished Result Display
            st.markdown("---")
            st.markdown("### Triage Result")

            # Display ticket context
            if sel_ticket:
                st.caption(f"Analysis for Company Ticket: **{sel_ticket.get('ticket_id')}**")
            else:
                st.caption("Analysis for Custom Submission: **NEW-0001** (Unique / User-submitted Problem)")

            # Priority indicator text (without emojis)
            priority_labels = {
                "P1": "P1 (Critical Outage / Core Blocker)",
                "P2": "P2 (Major Degradation)",
                "P3": "P3 (Standard Issue / Bug)",
                "P4": "P4 (Low / Informational / Billing)"
            }
            priority_display = priority_labels.get(res.urgency, res.urgency)

            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Priority:** {priority_display}")
                st.markdown(f"**Product Area:** {res.product_area}")
                st.markdown(f"**Issue Category:** {res.issue_category}")
                st.markdown(f"**Known Issue:** {'Yes' if res.known_issue else 'No'}")
            with col2:
                st.markdown(f"**Knowledge Base:** `{res.knowledge_base_document}`")
                st.markdown(f"**Responder Team:** `{res.responder_team}`")

            st.markdown("**Reasoning:**")
            st.write(res.reasoning)

            st.markdown("**Suggested Response:**")
            st.text_area(label="Suggested Response Content", value=res.draft_response, height=180, label_visibility="collapsed")


# ==============================================================================
# TAB 2: ACCOUNT HEALTH
# ==============================================================================
with tab_health:
    st.subheader("Account Health")
    st.write("Select a customer account to generate an actionable health brief.")

    account_choices = {f"{a['account_id']} - {a['company_name']} ({a['tier']})": a['account_id'] for a in accounts}
    selected_acc_label = st.selectbox("Account ID:", list(account_choices.keys()), index=1)
    selected_acc_id = account_choices[selected_acc_label]

    if st.button("Generate Account Brief", type="primary"):
        with st.spinner("Generating account brief..."):
            brief = health_summarizer.summarize(selected_acc_id)
            acc_meta = next((a for a in accounts if a["account_id"] == selected_acc_id), {})

        st.markdown("---")
        st.markdown(f"## Account Health Brief: {brief.company_name} ({brief.account_id})")
        st.write(f"**Tier:** {acc_meta.get('tier')} | **ARR:** ${acc_meta.get('arr_usd', 0):,.0f} | **90-Day Tickets:** {brief.total_tickets_90d} | **Open/Escalated:** {brief.open_tickets_count}")

        st.markdown("### Executive Summary")
        st.write(brief.executive_summary)

        st.markdown("### Open Risks & Flagged Issues")
        if not brief.open_risks:
            st.info("No critical risks or escalation flags detected in the last 90 days.")
        else:
            for r in brief.open_risks:
                st.markdown(f"""
                <div class="risk-item">
                    <b>Risk Type:</b> {r.risk_type} ({r.severity} Severity)<br>
                    <b>Explanation:</b> {r.explanation}
                    <div class="quote-card">
                        "{r.direct_quote}"
                    </div>
                    <small style="color: #716B61;">Source Ticket: <b>{r.ticket_id}</b></small>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("### Recommended Talking Points")
        for idx, point in enumerate(brief.recommended_talking_points, 1):
            st.markdown(f"- {point}")


# ==============================================================================
# TAB 3: EVALUATION
# ==============================================================================
with tab_eval:
    st.subheader("Evaluation")
    st.write("Run automated tests for the ticket triage and account health systems.")

    if st.button("Run Evaluation", type="primary"):
        with st.spinner("Running evaluation test suite..."):
            report = run_all_evaluations(verbose=False)

        meta = report["metadata"]
        results = report["results"]

        t1_results = [r for r in results if "Task 1" in r["task"]]
        t2_results = [r for r in results if "Task 2" in r["task"]]

        t1_passed = sum(1 for r in t1_results if r["passed"])
        t2_passed = sum(1 for r in t2_results if r["passed"])

        st.markdown("---")
        st.markdown("### Evaluation Summary")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div class="eval-stat-card">
                <b>Task 1: Ticket Triage</b><br>
                <span style="color: #52525B;">Total Tests: """ + str(len(t1_results)) + """</span><br>
                <span style="font-weight: 600;">Passed: """ + str(t1_passed) + """</span><br>
                <span style="color: #716B61;">Failed: """ + str(len(t1_results) - t1_passed) + """</span>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="eval-stat-card">
                <b>Task 2: Account Health</b><br>
                <span style="color: #52525B;">Total Tests: """ + str(len(t2_results)) + """</span><br>
                <span style="font-weight: 600;">Passed: """ + str(t2_passed) + """</span><br>
                <span style="color: #716B61;">Failed: """ + str(len(t2_results) - t2_passed) + """</span>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            score_pct = int(meta["overall_quality_score"] * 100)
            st.markdown("""
            <div class="eval-stat-card">
                <b>Overall Quality Score</b><br>
                <span style="font-size: 1.75rem; font-family: Georgia, serif; font-weight: 700; color: #111111;">""" + str(score_pct) + """%</span><br>
                <small style="color: #716B61;">""" + str(meta['passed_test_cases']) + " of " + str(meta['total_test_cases']) + """ tests passed</small>
            </div>
            """, unsafe_allow_html=True)

        with st.expander("View Detailed Results"):
            table_data = []
            for r in results:
                table_data.append({
                    "Test Case": r["name"],
                    "Task": r["task"],
                    "Pass/Fail": "PASS" if r["passed"] else "FAIL",
                    "Quality Score": f"{r['score']:.2f}",
                    "Reason": r["reason"]
                })
            st.dataframe(table_data, use_container_width=True, hide_index=True)

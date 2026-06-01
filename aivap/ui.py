from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import select

from aivap.db import init_db, session_scope
from aivap.exports import export_excel, export_pdf
from aivap.models import Agent, AuditLog, BenefitModel, CostModel, Engagement, InfrastructureCost, LLMConsumption, Program, RiskModel
from aivap.seed import seed
from aivap.services import dashboard_metrics, engagement_rows, input_summary_rows, portfolio_rows, program_options, trend_rows


INDUSTRIES = ["Utilities", "Banking", "Insurance", "Healthcare", "Manufacturing", "Retail", "Telecom", "Government", "Energy", "Oil and Gas"]
COST_CATEGORIES = ["Business Analysis", "Architecture", "Security", "Data Engineering", "AI Engineering", "Prompt Engineering", "Agent Development", "RAG Development", "MCP Development", "API Development", "Testing", "DevOps", "Release", "Hypercare", "Support", "Governance"]
BENEFIT_CATEGORIES = ["Productivity", "Quality", "Cost Reduction", "Risk Reduction", "Revenue Enablement", "Compliance Improvement", "Customer Experience", "Employee Experience", "Knowledge Retention"]
RISK_NAMES = ["Compliance Failure", "Outage", "Cyber Incident", "Human Error", "Knowledge Loss"]
SENIORITY_RATES = {"Junior": 85, "Consultant": 125, "Senior Consultant": 175, "Manager": 225, "Senior Manager": 300, "Director": 400, "Vice President": 525, "Partner": 650}
AGENT_TYPES = ["PM Agent", "Developer Agent", "Knowledge Agent", "Customer Service Agent", "Operations Agent", "Finance Agent", "Utility Agent", "Regulatory Agent", "Field Workforce Agent"]
LLM_PRICES = {
    "GPT-5": (0.005, 0.015),
    "GPT-4o": (0.0025, 0.01),
    "Claude Opus": (0.015, 0.075),
    "Claude Sonnet": (0.003, 0.015),
    "Gemini 2.5 Pro": (0.0035, 0.0105),
    "Gemini Flash": (0.00035, 0.00105),
    "Llama": (0.0005, 0.0008),
    "Mistral": (0.0007, 0.0011),
}
INFRA_COMPONENTS = ["Compute", "Storage", "Database", "Vector Database", "Networking", "Monitoring", "Security", "Backup", "Kubernetes", "API Gateway", "Load Balancer", "Logging", "SIEM"]


def money(value: float) -> str:
    return f"${value:,.0f}"


def info_label(label: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="field-label">
          <span>{label}</span>
          <span class="info-tip">i<span class="tip-text">{body}</span></span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def editable_grid(label: str, rows: list[dict], column_config: dict, key: str) -> pd.DataFrame:
    st.caption(label)
    return st.data_editor(
        pd.DataFrame(rows),
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config=column_config,
        key=key,
    )


def row_has_value(row: pd.Series, required_field: str) -> bool:
    value = row.get(required_field)
    return pd.notna(value) and str(value).strip() != ""


def number_value(value, default: float = 0.0) -> float:
    if pd.isna(value):
        return default
    return float(value)


def main() -> None:
    st.set_page_config(page_title="AIVAP", page_icon="AIVAP", layout="wide")
    init_db()
    st.markdown(
        """
        <style>
        .stApp { background: #f7f9fc; color: #102033; }
        [data-testid="stSidebar"] { background: #0b1f3a; }
        [data-testid="stSidebar"] * { color: white; }
        div[data-testid="stMetric"] { background: white; border: 1px solid #d9e2ec; border-radius: 8px; padding: 12px; }
        h1, h2, h3 { color: #0b1f3a; letter-spacing: 0; }
        .field-label { display: flex; align-items: center; gap: 8px; font-weight: 600; margin: 4px 0 2px; color: #102033; }
        .info-tip { position: relative; display: inline-flex; align-items: center; justify-content: center; width: 18px; height: 18px; border-radius: 50%; background: #0b1f3a; color: #ffffff; font-size: 12px; font-weight: 700; cursor: help; }
        .info-tip .tip-text { visibility: hidden; opacity: 0; position: absolute; left: 24px; top: -12px; z-index: 9999; width: 360px; background: #ffffff; color: #102033; border: 1px solid #c9d6e2; box-shadow: 0 8px 24px rgba(11, 31, 58, 0.18); border-radius: 8px; padding: 12px 14px; font-size: 13px; line-height: 1.35; font-weight: 400; transition: opacity 120ms ease-in-out; }
        .info-tip:hover .tip-text { visibility: visible; opacity: 1; }
        .tip-text strong { color: #0b1f3a; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.sidebar:
        st.title("AIVAP")
        page = st.radio("Navigation", ["Executive Dashboard", "Assessment Input", "Engagement Profile", "Cost Model", "Agent Portfolio", "Scenario Analysis", "Recommendations", "Exports"])
        if st.button("Seed / Reset Sample Data", use_container_width=True):
            seed()
            st.success("Sample data refreshed.")

    with session_scope() as db:
        metrics = dashboard_metrics(db)
        trends = pd.DataFrame(trend_rows(db))
        portfolio = pd.DataFrame(portfolio_rows(db))
        engagements = pd.DataFrame(engagement_rows(db))

        if page == "Executive Dashboard":
            executive_dashboard(metrics, trends, portfolio)
        elif page == "Assessment Input":
            assessment_input(db)
        elif page == "Engagement Profile":
            engagement_profile(engagements)
        elif page == "Cost Model":
            cost_model(metrics, trends)
        elif page == "Agent Portfolio":
            agent_portfolio(portfolio)
        elif page == "Scenario Analysis":
            scenario_analysis(metrics)
        elif page == "Recommendations":
            recommendations(metrics)
        else:
            exports(db)


def executive_dashboard(metrics: dict, trends: pd.DataFrame, portfolio: pd.DataFrame) -> None:
    st.title("Enterprise AI Value Assessment Platform")
    cols = st.columns(4)
    cols[0].metric("Total Investment", money(metrics["total_investment"]))
    cols[1].metric("Total Benefits", money(metrics["total_benefits"]))
    cols[2].metric("ROI", f"{metrics['roi']:.1%}")
    cols[3].metric("NPV", money(metrics["npv"]))
    cols = st.columns(4)
    cols[0].metric("IRR", f"{metrics['irr']:.1%}")
    cols[1].metric("Payback", f"{metrics['payback_period']:.1f} years")
    cols[2].metric("Cost / Agent", money(metrics["cost_per_agent"]))
    cols[3].metric("AI Maturity", f"{metrics['ai_maturity_score']:.1f}/5")

    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.line(trends, x="Year", y=["Investment", "Benefit", "Run Cost"], title="Cost and Benefit Trend", markers=True), use_container_width=True)
        st.plotly_chart(px.bar(portfolio.head(20), x="Agent", y="ROI", color="Type", title="Agent Portfolio ROI"), use_container_width=True)
    with right:
        waterfall = go.Figure(go.Waterfall(x=["Investment", "Run Cost", "Benefits", "Net"], y=[-metrics["total_investment"], -metrics["cost_avoidance"] * 0.2, metrics["total_benefits"], metrics["net_benefits"]]))
        waterfall.update_layout(title="Value Waterfall")
        st.plotly_chart(waterfall, use_container_width=True)
        st.plotly_chart(px.scatter(portfolio.head(80), x="ROI", y="Payback", size="Benefit", color="Type", title="Risk / Value Matrix"), use_container_width=True)


def engagement_profile(engagements: pd.DataFrame) -> None:
    st.header("Engagement Profile")
    query = st.text_input("Search")
    industry = st.multiselect("Industry", sorted(engagements["Industry"].unique()) if not engagements.empty else [])
    filtered = engagements.copy()
    if query:
        filtered = filtered[filtered.astype(str).apply(lambda row: row.str.contains(query, case=False).any(), axis=1)]
    if industry:
        filtered = filtered[filtered["Industry"].isin(industry)]
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.subheader("Utilities Template")
    st.json({
        "Utility Size": "5 Million Customers",
        "AMI Program": "4.5 Million Smart Meters",
        "MDMS": "Enterprise Scale",
        "Annual Meter Reads": "50 Billion",
        "Annual Operational Cost": "$120 Million",
        "Field Workforce": 1800,
        "Contact Center Users": 2500,
        "IT Staff": 850,
        "Digital Transformation Budget": "$50 Million",
    })


def cost_model(metrics: dict, trends: pd.DataFrame) -> None:
    st.header("AI Program Cost Model")
    st.metric("Total Investment", money(metrics["total_investment"]))
    cols = st.columns(3)
    cols[0].metric("Development", money(metrics["development_investment"]))
    cols[1].metric("Infrastructure", money(metrics["infrastructure_investment"]))
    cols[2].metric("LLM Consumption", money(metrics["llm_investment"]))
    st.plotly_chart(px.area(trends, x="Year", y=["Investment", "Run Cost"], title="5-Year Cost Growth Model"), use_container_width=True)
    st.dataframe(trends, use_container_width=True, hide_index=True)


def agent_portfolio(portfolio: pd.DataFrame) -> None:
    st.header("Agent Portfolio")
    st.dataframe(portfolio, use_container_width=True, hide_index=True)
    st.plotly_chart(px.treemap(portfolio, path=["Type", "Agent"], values="Benefit", color="ROI", title="Agent Benefit and ROI"), use_container_width=True)


def scenario_analysis(metrics: dict) -> None:
    st.header("Scenario Analysis")
    adoption = st.slider("Adoption Multiplier", 0.5, 1.5, 1.0, 0.05)
    cost = st.slider("Cost Multiplier", 0.7, 1.6, 1.0, 0.05)
    rows = []
    for scenario, factor in {"Conservative": 0.65, "Expected": 1.0, "Aggressive": 1.35, "Best Case": 1.6, "Worst Case": 0.35, "Monte Carlo": 1.08}.items():
        investment = metrics["total_investment"] * cost
        benefits = metrics["total_benefits"] * factor * adoption
        rows.append({"Scenario": scenario, "Investment": investment, "Benefits": benefits, "ROI": (benefits - investment) / investment})
    frame = pd.DataFrame(rows)
    st.plotly_chart(px.bar(frame, x="Scenario", y="ROI", color="Scenario", title="Scenario ROI"), use_container_width=True)
    st.dataframe(frame, use_container_width=True, hide_index=True)


def recommendations(metrics: dict) -> None:
    st.header("Executive Recommendations")
    st.metric("Decision", metrics["recommendation"])
    st.write(metrics["recommendation_text"])
    st.progress(min(max(metrics["automation_rate"], 0), 1), text=f"Automation Rate {metrics['automation_rate']:.0%}")


def exports(db) -> None:
    st.header("Exports")
    col1, col2 = st.columns(2)
    if col1.button("Generate CFO Workbook", use_container_width=True):
        path = export_excel(db, Path("outputs/aivap_cfo_workbook.xlsx"))
        st.success(f"Generated {path}")
    if col2.button("Generate Executive PDF", use_container_width=True):
        path = export_pdf(db, Path("outputs/aivap_executive_summary.pdf"))
        st.success(f"Generated {path}")


def assessment_input(db) -> None:
    st.header("Assessment Input")
    st.caption("Inputs are saved to local SQLite and immediately become part of dashboard calculations and exports.")
    create_assessment_form(db)
    options = program_options(db)
    if not options:
        st.info("Create an assessment profile to unlock cost, benefit, risk, LLM, infrastructure, and agent inputs.")
        return
    selected_label = st.selectbox("Active assessment", list(options.keys()))
    program_id = options[selected_label]
    program = db.get(Program, program_id)
    engagement = db.get(Engagement, program.engagement_id)
    tabs = st.tabs(["Profile", "Cost", "Benefits", "Risk", "LLM", "Infrastructure", "Agents", "Saved Inputs"])
    with tabs[0]:
        edit_profile_form(db, engagement, program)
    with tabs[1]:
        cost_input_form(db, program)
    with tabs[2]:
        benefit_input_form(db, program)
    with tabs[3]:
        risk_input_form(db, program)
    with tabs[4]:
        llm_input_form(db, program)
    with tabs[5]:
        infrastructure_input_form(db, program)
    with tabs[6]:
        agent_input_form(db, program)
    with tabs[7]:
        saved_inputs(db, program.id)


def audit(db, entity: str, entity_id: int, action: str, details: str) -> None:
    db.add(AuditLog(entity=entity, entity_id=entity_id, action=action, actor="local user", details=details))


def create_assessment_form(db) -> None:
    with st.expander("Create new assessment", expanded=False):
        with st.form("create_assessment"):
            col1, col2, col3 = st.columns(3)
            client = col1.text_input("Client Name", "New Enterprise Client")
            industry = col2.selectbox("Industry", INDUSTRIES)
            region = col3.text_input("Region", "North America")
            account = col1.text_input("Account", "Strategic Account")
            program_name = col2.text_input("Program Name", "AI Value Assessment")
            sponsor = col3.text_input("Executive Sponsor", "CIO")
            objective = st.text_area("Business Objective", "Quantify the investment, benefits, risks, and operating model for an enterprise AI program.")
            submitted = st.form_submit_button("Create Assessment", use_container_width=True)
            if submitted:
                engagement = Engagement(
                    client_name=client,
                    industry=industry,
                    region=region,
                    account=account,
                    engagement_manager="Engagement Manager",
                    account_executive="Account Executive",
                    client_partner="Client Partner",
                    delivery_executive="Delivery Executive",
                    program_name=program_name,
                    business_objective=objective,
                    transformation_theme="AI Transformation",
                    strategic_initiative="Enterprise AI Value Realization",
                    current_state="Baseline to be captured through assessment inputs.",
                    target_state="Target operating model and value case to be refined.",
                    executive_sponsor=sponsor,
                    budget_owner="Transformation Office",
                )
                db.add(engagement)
                db.flush()
                program = Program(
                    engagement_id=engagement.id,
                    name=program_name,
                    description=objective,
                    owner="AI Architect",
                    maturity_score=3.0,
                    adoption_rate=0.6,
                )
                db.add(program)
                db.flush()
                audit(db, "engagement", engagement.id, "created", "Assessment profile created from Streamlit input form.")
                db.commit()
                st.success("Assessment created.")
                st.rerun()


def edit_profile_form(db, engagement: Engagement, program: Program) -> None:
    with st.form("edit_profile"):
        col1, col2, col3 = st.columns(3)
        engagement.client_name = col1.text_input("Client Name", engagement.client_name)
        engagement.industry = col2.selectbox("Industry", INDUSTRIES, index=INDUSTRIES.index(engagement.industry) if engagement.industry in INDUSTRIES else 0)
        engagement.region = col3.text_input("Region", engagement.region)
        engagement.account = col1.text_input("Account", engagement.account)
        engagement.engagement_manager = col2.text_input("Engagement Manager", engagement.engagement_manager)
        engagement.account_executive = col3.text_input("Account Executive", engagement.account_executive)
        engagement.client_partner = col1.text_input("Client Partner", engagement.client_partner)
        engagement.delivery_executive = col2.text_input("Delivery Executive", engagement.delivery_executive)
        engagement.executive_sponsor = col3.text_input("Executive Sponsor", engagement.executive_sponsor)
        program.name = st.text_input("Program Name", program.name)
        engagement.program_name = program.name
        engagement.business_objective = st.text_area("Business Objective", engagement.business_objective)
        engagement.transformation_theme = st.text_input("Transformation Theme", engagement.transformation_theme)
        engagement.strategic_initiative = st.text_input("Strategic Initiative", engagement.strategic_initiative)
        engagement.current_state = st.text_area("Current State", engagement.current_state)
        engagement.target_state = st.text_area("Target State", engagement.target_state)
        engagement.budget_owner = st.text_input("Budget Owner", engagement.budget_owner)
        program.description = engagement.business_objective
        program.owner = st.text_input("Program Owner", program.owner)
        info_label(
            "AI Maturity Score",
            "<strong>1</strong>: early experiments, weak governance, limited data readiness.<br>"
            "<strong>2</strong>: some pilots, fragmented ownership, inconsistent standards.<br>"
            "<strong>3</strong>: usable foundation, reusable patterns beginning, governance forming.<br>"
            "<strong>4</strong>: strong operating model, reusable platforms, measurable delivery.<br>"
            "<strong>5</strong>: enterprise-scale AI with governance, monitoring, automation, and value tracking.",
        )
        program.maturity_score = st.slider("AI Maturity Score", 1.0, 5.0, float(program.maturity_score), 0.1, label_visibility="collapsed")
        info_label(
            "Adoption Rate",
            "<strong>0.25 / 25%</strong>: pilot adoption by a small user group.<br>"
            "<strong>0.60 / 60%</strong>: meaningful business adoption across target teams.<br>"
            "<strong>0.85 / 85%</strong>: broad enterprise usage and embedded workflow adoption.",
        )
        program.adoption_rate = st.slider("Adoption Rate", 0.0, 1.0, float(program.adoption_rate), 0.01, label_visibility="collapsed")
        if st.form_submit_button("Save Profile", use_container_width=True):
            engagement.version += 1
            audit(db, "engagement", engagement.id, "updated", "Profile and program assumptions updated from input form.")
            db.commit()
            st.success("Profile saved.")
            st.rerun()


def cost_input_form(db, program: Program) -> None:
    default_rows = [
        {"Category": "Business Analysis", "Role": "Senior Consultant", "Seniority": "Senior Consultant", "People": 2, "Rate / Hour": 175.0, "Hours / Person": 240.0, "Region": "North America"},
        {"Category": "Architecture", "Role": "Enterprise Architect", "Seniority": "Director", "People": 1, "Rate / Hour": 400.0, "Hours / Person": 160.0, "Region": "North America"},
        {"Category": "AI Engineering", "Role": "AI Engineer", "Seniority": "Consultant", "People": 3, "Rate / Hour": 125.0, "Hours / Person": 320.0, "Region": "North America"},
    ]
    with st.form("cost_input"):
        frame = editable_grid(
            "Add multiple cost rows. Total cost is People x Rate / Hour x Hours / Person.",
            default_rows,
            {
                "Category": st.column_config.SelectboxColumn("Category", options=COST_CATEGORIES, required=True),
                "Seniority": st.column_config.SelectboxColumn("Seniority", options=list(SENIORITY_RATES.keys()), required=True),
                "People": st.column_config.NumberColumn("People", min_value=0, step=1),
                "Rate / Hour": st.column_config.NumberColumn("Rate / Hour", min_value=0, step=5, format="$%.2f"),
                "Hours / Person": st.column_config.NumberColumn("Hours / Person", min_value=0, step=8),
            },
            "cost_grid",
        )
        total = sum(number_value(row["People"], 1) * number_value(row["Rate / Hour"]) * number_value(row["Hours / Person"]) for _, row in frame.iterrows() if row_has_value(row, "Category"))
        st.metric("Batch Cost Total", money(total))
        if st.form_submit_button("Save Cost Rows", use_container_width=True):
            saved = 0
            for _, row in frame.iterrows():
                if not row_has_value(row, "Category"):
                    continue
                people = number_value(row.get("People"), 1)
                hours_per_person = number_value(row.get("Hours / Person"))
                item = CostModel(
                    program_id=program.id,
                    category=str(row["Category"]),
                    role=str(row.get("Role") or row.get("Seniority") or row["Category"]),
                    rate=number_value(row.get("Rate / Hour")),
                    hours=people * hours_per_person,
                    region=str(row.get("Region") or "North America"),
                    seniority=str(row.get("Seniority") or "Consultant"),
                )
                db.add(item)
                db.flush()
                audit(db, "cost_model", item.id, "created", f"Cost input saved for {program.name}.")
                saved += 1
            db.commit()
            st.success(f"Saved {saved} cost rows.")
            st.rerun()


def benefit_input_form(db, program: Program) -> None:
    default_rows = [
        {"Category": "Productivity", "Current Time": 8.0, "Future Time": 3.0, "Frequency": 5000.0, "Labor Rate": 125.0, "Current Cost": 0.0, "Future Cost": 0.0},
        {"Category": "Quality", "Current Time": 0.0, "Future Time": 0.0, "Frequency": 0.0, "Labor Rate": 0.0, "Current Cost": 250000.0, "Future Cost": 100000.0},
        {"Category": "Customer Experience", "Current Time": 5.0, "Future Time": 2.0, "Frequency": 12000.0, "Labor Rate": 95.0, "Current Cost": 50000.0, "Future Cost": 20000.0},
    ]
    with st.form("benefit_input"):
        frame = editable_grid(
            "Add multiple benefit rows. Savings are calculated from productivity time reduction plus current-to-future cost reduction.",
            default_rows,
            {
                "Category": st.column_config.SelectboxColumn("Category", options=BENEFIT_CATEGORIES, required=True),
                "Current Time": st.column_config.NumberColumn("Current Time", min_value=0, step=0.5),
                "Future Time": st.column_config.NumberColumn("Future Time", min_value=0, step=0.5),
                "Frequency": st.column_config.NumberColumn("Frequency", min_value=0, step=100),
                "Labor Rate": st.column_config.NumberColumn("Labor Rate", min_value=0, step=5, format="$%.2f"),
                "Current Cost": st.column_config.NumberColumn("Current Cost", min_value=0, step=10000, format="$%.2f"),
                "Future Cost": st.column_config.NumberColumn("Future Cost", min_value=0, step=10000, format="$%.2f"),
            },
            "benefit_grid",
        )
        total = sum(max(number_value(row["Current Time"]) - number_value(row["Future Time"]), 0) * number_value(row["Frequency"]) * number_value(row["Labor Rate"]) + max(number_value(row["Current Cost"]) - number_value(row["Future Cost"]), 0) for _, row in frame.iterrows() if row_has_value(row, "Category"))
        st.metric("Batch Annual Savings", money(total))
        if st.form_submit_button("Save Benefit Rows", use_container_width=True):
            saved = 0
            for _, row in frame.iterrows():
                if not row_has_value(row, "Category"):
                    continue
                item = BenefitModel(program_id=program.id, category=str(row["Category"]), current_time=number_value(row.get("Current Time")), future_time=number_value(row.get("Future Time")), frequency=number_value(row.get("Frequency")), labor_rate=number_value(row.get("Labor Rate")), current_cost=number_value(row.get("Current Cost")), future_cost=number_value(row.get("Future Cost")))
                db.add(item)
                db.flush()
                audit(db, "benefit_model", item.id, "created", f"Benefit input saved for {program.name}.")
                saved += 1
            db.commit()
            st.success(f"Saved {saved} benefit rows.")
            st.rerun()


def risk_input_form(db, program: Program) -> None:
    default_rows = [
        {"Risk": "Compliance Failure", "Probability": 0.12, "Impact": 1500000.0, "Mitigation": "Compliance controls, evidence capture, and legal review."},
        {"Risk": "Cyber Incident", "Probability": 0.08, "Impact": 3000000.0, "Mitigation": "Security architecture review, monitoring, and red-team testing."},
        {"Risk": "Human Error", "Probability": 0.18, "Impact": 750000.0, "Mitigation": "Human approval gates, training, and exception workflow."},
    ]
    with st.form("risk_input"):
        frame = editable_grid(
            "Add multiple risk rows. Exposure is Probability x Impact.",
            default_rows,
            {
                "Risk": st.column_config.SelectboxColumn("Risk", options=RISK_NAMES, required=True),
                "Probability": st.column_config.NumberColumn("Probability", min_value=0, max_value=1, step=0.01),
                "Impact": st.column_config.NumberColumn("Impact", min_value=0, step=50000, format="$%.2f"),
            },
            "risk_grid",
        )
        total = sum(number_value(row["Probability"]) * number_value(row["Impact"]) for _, row in frame.iterrows() if row_has_value(row, "Risk"))
        st.metric("Batch Risk Exposure", money(total))
        if st.form_submit_button("Save Risk Rows", use_container_width=True):
            saved = 0
            for _, row in frame.iterrows():
                if not row_has_value(row, "Risk"):
                    continue
                item = RiskModel(program_id=program.id, risk_name=str(row["Risk"]), probability=number_value(row.get("Probability")), impact=number_value(row.get("Impact")), mitigation=str(row.get("Mitigation") or "Mitigation to be defined."))
                db.add(item)
                db.flush()
                audit(db, "risk_model", item.id, "created", f"Risk input saved for {program.name}.")
                saved += 1
            db.commit()
            st.success(f"Saved {saved} risk rows.")
            st.rerun()


def llm_input_form(db, program: Program) -> None:
    default_rows = [
        {"Model": "GPT-5", "Prompt Tokens": 1500.0, "Completion Tokens": 700.0, "Users": 500.0, "Daily Requests": 8.0, "Growth Rate": 0.15, "Peak Multiplier": 1.5, "Prompt Price / 1K": 0.005, "Completion Price / 1K": 0.015},
        {"Model": "GPT-4o", "Prompt Tokens": 1200.0, "Completion Tokens": 500.0, "Users": 1200.0, "Daily Requests": 6.0, "Growth Rate": 0.12, "Peak Multiplier": 1.3, "Prompt Price / 1K": 0.0025, "Completion Price / 1K": 0.01},
        {"Model": "Gemini Flash", "Prompt Tokens": 900.0, "Completion Tokens": 350.0, "Users": 2500.0, "Daily Requests": 10.0, "Growth Rate": 0.2, "Peak Multiplier": 1.8, "Prompt Price / 1K": 0.00035, "Completion Price / 1K": 0.00105},
    ]
    with st.form("llm_input"):
        frame = editable_grid(
            "Add multiple LLM usage rows. Annual cost uses token volume, users, daily requests, growth, peak multiplier, and editable local pricing.",
            default_rows,
            {
                "Model": st.column_config.SelectboxColumn("Model", options=list(LLM_PRICES.keys()), required=True),
                "Prompt Tokens": st.column_config.NumberColumn("Prompt Tokens", min_value=0, step=100),
                "Completion Tokens": st.column_config.NumberColumn("Completion Tokens", min_value=0, step=100),
                "Users": st.column_config.NumberColumn("Users", min_value=0, step=50),
                "Daily Requests": st.column_config.NumberColumn("Daily Requests", min_value=0, step=1),
                "Growth Rate": st.column_config.NumberColumn("Growth Rate", min_value=0, max_value=1, step=0.01),
                "Peak Multiplier": st.column_config.NumberColumn("Peak Multiplier", min_value=1, step=0.1),
                "Prompt Price / 1K": st.column_config.NumberColumn("Prompt Price / 1K", min_value=0, step=0.0001, format="$%.5f"),
                "Completion Price / 1K": st.column_config.NumberColumn("Completion Price / 1K", min_value=0, step=0.0001, format="$%.5f"),
            },
            "llm_grid",
        )
        total = sum(((number_value(row["Prompt Tokens"]) / 1000 * number_value(row["Prompt Price / 1K"])) + (number_value(row["Completion Tokens"]) / 1000 * number_value(row["Completion Price / 1K"]))) * number_value(row["Users"]) * number_value(row["Daily Requests"]) * 365 * number_value(row["Peak Multiplier"], 1) * (1 + number_value(row["Growth Rate"])) for _, row in frame.iterrows() if row_has_value(row, "Model"))
        st.metric("Batch Annual LLM Cost", money(total))
        if st.form_submit_button("Save LLM Rows", use_container_width=True):
            saved = 0
            for _, row in frame.iterrows():
                if not row_has_value(row, "Model"):
                    continue
                item = LLMConsumption(program_id=program.id, model_name=str(row["Model"]), prompt_tokens=number_value(row.get("Prompt Tokens")), completion_tokens=number_value(row.get("Completion Tokens")), users=number_value(row.get("Users")), daily_requests=number_value(row.get("Daily Requests")), growth_rate=number_value(row.get("Growth Rate")), peak_multiplier=number_value(row.get("Peak Multiplier"), 1), prompt_price_per_1k=number_value(row.get("Prompt Price / 1K")), completion_price_per_1k=number_value(row.get("Completion Price / 1K")))
                db.add(item)
                db.flush()
                audit(db, "llm_consumption", item.id, "created", f"LLM input saved for {program.name}.")
                saved += 1
            db.commit()
            st.success(f"Saved {saved} LLM rows.")
            st.rerun()


def infrastructure_input_form(db, program: Program) -> None:
    default_rows = [
        {"Provider": "Azure", "Component": "Compute", "Environment": "Prod", "Monthly Cost": 45000.0, "Annual Growth": 0.12},
        {"Provider": "Azure", "Component": "Vector Database", "Environment": "Prod", "Monthly Cost": 18000.0, "Annual Growth": 0.18},
        {"Provider": "Hybrid", "Component": "Monitoring", "Environment": "DR", "Monthly Cost": 12000.0, "Annual Growth": 0.08},
    ]
    with st.form("infrastructure_input"):
        frame = editable_grid(
            "Add multiple infrastructure rows across provider, component, and environment.",
            default_rows,
            {
                "Provider": st.column_config.SelectboxColumn("Provider", options=["AWS", "Azure", "GCP", "Hybrid"], required=True),
                "Component": st.column_config.SelectboxColumn("Component", options=INFRA_COMPONENTS, required=True),
                "Environment": st.column_config.SelectboxColumn("Environment", options=["Dev", "SIT", "UAT", "Prod", "DR"], required=True),
                "Monthly Cost": st.column_config.NumberColumn("Monthly Cost", min_value=0, step=1000, format="$%.2f"),
                "Annual Growth": st.column_config.NumberColumn("Annual Growth", min_value=0, max_value=1, step=0.01),
            },
            "infra_grid",
        )
        total = sum(sum(number_value(row["Monthly Cost"]) * 12 * ((1 + number_value(row["Annual Growth"])) ** year) for year in range(5)) for _, row in frame.iterrows() if row_has_value(row, "Provider"))
        st.metric("Batch 5-Year Infrastructure Cost", money(total))
        if st.form_submit_button("Save Infrastructure Rows", use_container_width=True):
            saved = 0
            for _, row in frame.iterrows():
                if not row_has_value(row, "Provider"):
                    continue
                item = InfrastructureCost(program_id=program.id, provider=str(row["Provider"]), component=str(row.get("Component") or "Compute"), environment=str(row.get("Environment") or "Prod"), monthly_cost=number_value(row.get("Monthly Cost")), annual_growth_rate=number_value(row.get("Annual Growth")))
                db.add(item)
                db.flush()
                audit(db, "infrastructure_cost", item.id, "created", f"Infrastructure input saved for {program.name}.")
                saved += 1
            db.commit()
            st.success(f"Saved {saved} infrastructure rows.")
            st.rerun()


def agent_input_form(db, program: Program) -> None:
    default_rows = [
        {"Agent Name": "Executive Reporting Agent", "Agent Type": "PM Agent", "Build Cost": 250000.0, "Run Cost": 60000.0, "Maintenance Cost": 45000.0, "Annual Benefit": 800000.0},
        {"Agent Name": "Knowledge Retrieval Agent", "Agent Type": "Knowledge Agent", "Build Cost": 350000.0, "Run Cost": 85000.0, "Maintenance Cost": 65000.0, "Annual Benefit": 1200000.0},
        {"Agent Name": "Customer Self-Service Agent", "Agent Type": "Customer Service Agent", "Build Cost": 550000.0, "Run Cost": 140000.0, "Maintenance Cost": 90000.0, "Annual Benefit": 2400000.0},
    ]
    with st.form("agent_input"):
        frame = editable_grid(
            "Add multiple agents to the portfolio.",
            default_rows,
            {
                "Agent Type": st.column_config.SelectboxColumn("Agent Type", options=AGENT_TYPES, required=True),
                "Build Cost": st.column_config.NumberColumn("Build Cost", min_value=0, step=10000, format="$%.2f"),
                "Run Cost": st.column_config.NumberColumn("Run Cost", min_value=0, step=5000, format="$%.2f"),
                "Maintenance Cost": st.column_config.NumberColumn("Maintenance Cost", min_value=0, step=5000, format="$%.2f"),
                "Annual Benefit": st.column_config.NumberColumn("Annual Benefit", min_value=0, step=25000, format="$%.2f"),
            },
            "agent_grid",
        )
        total_benefit = sum(number_value(row["Annual Benefit"]) for _, row in frame.iterrows() if row_has_value(row, "Agent Name"))
        st.metric("Batch Annual Agent Benefit", money(total_benefit))
        if st.form_submit_button("Save Agent Rows", use_container_width=True):
            saved = 0
            for _, row in frame.iterrows():
                if not row_has_value(row, "Agent Name"):
                    continue
                item = Agent(program_id=program.id, name=str(row["Agent Name"]), agent_type=str(row.get("Agent Type") or "Knowledge Agent"), build_cost=number_value(row.get("Build Cost")), run_cost=number_value(row.get("Run Cost")), maintenance_cost=number_value(row.get("Maintenance Cost")), benefit=number_value(row.get("Annual Benefit")))
                db.add(item)
                db.flush()
                audit(db, "agent", item.id, "created", f"Agent input saved for {program.name}.")
                saved += 1
            db.commit()
            st.success(f"Saved {saved} agent rows.")
            st.rerun()


def saved_inputs(db, program_id: int) -> None:
    summaries = input_summary_rows(db, program_id)
    for title, rows in summaries.items():
        st.subheader(title)
        frame = pd.DataFrame(rows)
        if frame.empty:
            st.caption("No records saved yet.")
        else:
            st.dataframe(frame, use_container_width=True, hide_index=True)

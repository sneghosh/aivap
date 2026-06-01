from random import Random

from sqlalchemy import delete, select

from aivap.db import init_db, session_scope
from aivap.models import Agent, AuditLog, BenefitModel, CostModel, Engagement, FinancialProjection, InfrastructureCost, LLMConsumption, Program, RiskModel, ScenarioResult, User


INDUSTRIES = ["Utilities", "Banking", "Insurance", "Healthcare", "Manufacturing", "Retail", "Telecom", "Government", "Energy", "Oil and Gas"]
PROGRAM_NAMES = [
    "Agentic Outage Prediction Platform", "AI Assisted Workforce Dispatch", "AI Status Reporting Agent",
    "AI Developer Productivity Agent", "Knowledge Retrieval Agent", "Customer Self-Service Agent",
    "Billing Inquiry Agent", "Meter Data Investigation Agent", "Revenue Protection Agent", "Grid Health Agent",
    "Demand Forecasting Agent", "Vegetation Management Agent", "Asset Health Agent", "Executive Reporting Agent",
    "Regulatory Compliance Agent", "Claims Triage Agent", "Policy Servicing Agent", "Fraud Investigation Agent",
    "Loan Origination Copilot", "KYC Review Agent", "Contact Center Resolution Agent", "Network Fault Agent",
    "Field Safety Agent", "Supplier Risk Agent", "Plant Maintenance Agent", "Quality Inspection Agent",
    "Treasury Forecasting Agent", "Finance Close Agent", "Procurement Negotiation Agent", "Contract Review Agent",
    "Data Catalog Agent", "Architecture Review Agent", "Cyber Control Agent", "Change Impact Agent",
    "Testing Automation Agent", "Release Readiness Agent", "Portfolio Value Agent", "Executive Briefing Agent",
    "Customer Churn Agent", "Personalized Offer Agent", "Inventory Optimization Agent", "Demand Sensing Agent",
    "Clinical Documentation Agent", "Prior Authorization Agent", "Public Benefits Agent", "Permit Review Agent",
    "Pipeline Integrity Agent", "Trading Surveillance Agent", "ESG Reporting Agent", "Workforce Planning Agent",
]
COST_CATEGORIES = ["Business Analysis", "Architecture", "Security", "Data Engineering", "AI Engineering", "Prompt Engineering", "Agent Development", "RAG Development", "MCP Development", "API Development", "Testing", "DevOps", "Release", "Hypercare", "Support", "Governance"]
BENEFIT_CATEGORIES = ["Productivity", "Quality", "Cost Reduction", "Risk Reduction", "Revenue Enablement", "Compliance Improvement", "Customer Experience", "Employee Experience", "Knowledge Retention"]
RISK_NAMES = ["Compliance Failure", "Outage", "Cyber Incident", "Human Error", "Knowledge Loss"]
RATES = {"Junior": 85, "Consultant": 125, "Senior Consultant": 175, "Manager": 225, "Senior Manager": 300, "Director": 400, "Vice President": 525, "Partner": 650}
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


def seed() -> None:
    rng = Random(42)
    init_db()
    with session_scope() as db:
        for model in [AuditLog, ScenarioResult, FinancialProjection, InfrastructureCost, LLMConsumption, RiskModel, BenefitModel, CostModel, Agent, Program, Engagement, User]:
            db.execute(delete(model))
        users = [
            User(name=role, role=role, email=f"{role.lower().replace(' ', '.')}@aivap.local")
            for role in ["Engagement Manager", "Delivery Manager", "Program Manager", "Enterprise Architect", "AI Architect", "Account Executive", "CIO", "CFO", "Executive Reviewer"]
        ]
        db.add_all(users)
        db.flush()
        for i in range(50):
            industry = INDUSTRIES[i % len(INDUSTRIES)]
            engagement = Engagement(
                client_name=f"{industry} Enterprise {i + 1:02d}",
                industry=industry,
                region=["North America", "Europe", "APAC", "India", "Middle East"][i % 5],
                account=f"Strategic Account {1000 + i}",
                engagement_manager="Engagement Manager",
                account_executive="Account Executive",
                client_partner="Client Partner",
                delivery_executive="Delivery Executive",
                program_name=f"{industry} AI Transformation Wave {i + 1}",
                business_objective=f"Improve {industry.lower()} operating margin, resilience, and customer experience using governed agentic AI.",
                transformation_theme=["Operational Excellence", "Digital Workforce", "Risk Intelligence", "Customer Transformation"][i % 4],
                strategic_initiative=["AI Factory", "Data Modernization", "Autonomous Operations", "Experience Reinvention"][i % 4],
                current_state="Manual triage, fragmented knowledge repositories, limited predictive analytics, and inconsistent executive value tracking.",
                target_state="Governed AI agent portfolio with auditable workflows, measurable benefits, and scalable operating model.",
                executive_sponsor=["CIO", "CTO", "CFO", "COO"][i % 4],
                budget_owner=["Technology", "Operations", "Finance", "Transformation Office"][i % 4],
            )
            db.add(engagement)
            db.flush()
            program = Program(
                engagement_id=engagement.id,
                name=PROGRAM_NAMES[i],
                description=f"Enterprise-grade {PROGRAM_NAMES[i].lower()} for {industry.lower()} transformation and financial value realization.",
                owner=["AI Architect", "Program Manager", "Enterprise Architect"][i % 3],
                maturity_score=round(rng.uniform(2.5, 4.8), 2),
                adoption_rate=round(rng.uniform(0.45, 0.86), 2),
            )
            db.add(program)
            db.flush()
            for j in range(4):
                build = rng.randint(180_000, 950_000)
                run = rng.randint(45_000, 220_000)
                maintenance = rng.randint(35_000, 180_000)
                benefit = rng.randint(700_000, 4_500_000)
                db.add(Agent(program_id=program.id, name=f"{PROGRAM_NAMES[i]} - {AGENT_TYPES[(i + j) % len(AGENT_TYPES)]}", agent_type=AGENT_TYPES[(i + j) % len(AGENT_TYPES)], build_cost=build, run_cost=run, maintenance_cost=maintenance, benefit=benefit))
            for j in range(2):
                model_name = list(LLM_PRICES)[(i + j) % len(LLM_PRICES)]
                prompt_price, completion_price = LLM_PRICES[model_name]
                db.add(LLMConsumption(
                    program_id=program.id,
                    model_name=model_name,
                    prompt_tokens=rng.randint(700, 3500),
                    completion_tokens=rng.randint(300, 1800),
                    users=rng.randint(200, 3500),
                    daily_requests=rng.randint(3, 35),
                    growth_rate=round(rng.uniform(0.08, 0.28), 2),
                    peak_multiplier=round(rng.uniform(1.1, 2.4), 2),
                    prompt_price_per_1k=prompt_price,
                    completion_price_per_1k=completion_price,
                ))
            for j in range(3):
                db.add(InfrastructureCost(
                    program_id=program.id,
                    provider=["AWS", "Azure", "GCP", "Hybrid"][(i + j) % 4],
                    component=INFRA_COMPONENTS[(i + j) % len(INFRA_COMPONENTS)],
                    environment=["Dev", "SIT", "UAT", "Prod", "DR"][(i + j) % 5],
                    monthly_cost=rng.randint(8_000, 85_000),
                    annual_growth_rate=round(rng.uniform(0.05, 0.22), 2),
                ))
            for j in range(20):
                seniority = list(RATES)[(i + j) % len(RATES)]
                db.add(CostModel(program_id=program.id, category=COST_CATEGORIES[j % len(COST_CATEGORIES)], role=f"{seniority} {COST_CATEGORIES[j % len(COST_CATEGORIES)]}", rate=RATES[seniority], hours=rng.randint(80, 680), region=engagement.region, seniority=seniority))
                db.add(BenefitModel(program_id=program.id, category=BENEFIT_CATEGORIES[j % len(BENEFIT_CATEGORIES)], current_time=rng.uniform(2.0, 12.0), future_time=rng.uniform(0.5, 4.0), frequency=rng.randint(500, 20_000), labor_rate=rng.randint(55, 175), current_cost=rng.randint(120_000, 1_500_000), future_cost=rng.randint(40_000, 900_000)))
                db.add(RiskModel(program_id=program.id, risk_name=RISK_NAMES[j % len(RISK_NAMES)], probability=round(rng.uniform(0.03, 0.28), 2), impact=rng.randint(250_000, 6_000_000), mitigation="Governed rollout, human approval gates, security review, adoption plan, and executive value tracking."))
            for year in range(1, 6):
                db.add(FinancialProjection(program_id=program.id, year=year, investment=rng.randint(120_000, 600_000) if year == 1 else rng.randint(30_000, 180_000), benefit=rng.randint(650_000, 3_500_000) * year / 3, run_cost=rng.randint(80_000, 420_000)))
            for scenario, factor in {"Conservative": 0.65, "Expected": 1.0, "Aggressive": 1.35, "Best Case": 1.6, "Worst Case": 0.35, "Monte Carlo": rng.uniform(0.75, 1.25)}.items():
                db.add(ScenarioResult(program_id=program.id, scenario=scenario, roi=round(factor * rng.uniform(0.35, 2.4), 3), npv=factor * rng.randint(500_000, 9_000_000), payback_period=round(rng.uniform(1.2, 4.8) / factor, 2)))
            db.add(AuditLog(entity="engagement", entity_id=engagement.id, action="seeded", actor="system", details="Deterministic executive-grade sample assessment created."))
        db.commit()


if __name__ == "__main__":
    seed()
    with session_scope() as db:
        count = db.scalar(select(Program).count()) if False else len(db.scalars(select(Program)).all())
        print(f"Seeded AIVAP database with {count} programs.")

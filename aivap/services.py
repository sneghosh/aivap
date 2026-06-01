from sqlalchemy import func, select
from sqlalchemy.orm import Session

from aivap.calculators import irr, npv, payback_period, recommendation, roi
from aivap.models import Agent, BenefitModel, CostModel, Engagement, FinancialProjection, InfrastructureCost, LLMConsumption, Program, RiskModel


def dashboard_metrics(db: Session) -> dict:
    development_investment = db.scalar(select(func.coalesce(func.sum(CostModel.rate * CostModel.hours), 0))) or 0
    infrastructure_investment = sum(item.five_year_cost for item in db.scalars(select(InfrastructureCost)).all())
    llm_investment = sum(item.annual_cost * 5 for item in db.scalars(select(LLMConsumption)).all())
    investment = development_investment + infrastructure_investment + llm_investment
    benefits = db.scalar(select(func.coalesce(func.sum((BenefitModel.current_time - BenefitModel.future_time) * BenefitModel.frequency * BenefitModel.labor_rate + BenefitModel.current_cost - BenefitModel.future_cost), 0))) or 0
    run_cost = db.scalar(select(func.coalesce(func.sum(Agent.run_cost + Agent.maintenance_cost), 0))) or 0
    risk = db.scalar(select(func.coalesce(func.sum(RiskModel.probability * RiskModel.impact), 0))) or 0
    agents = db.scalar(select(func.count(Agent.id))) or 0
    programs = db.scalar(select(func.count(Program.id))) or 0
    maturity = db.scalar(select(func.coalesce(func.avg(Program.maturity_score), 0))) or 0
    adoption = db.scalar(select(func.coalesce(func.avg(Program.adoption_rate), 0))) or 0
    cash_flows = [-investment] + [benefits / 5 - run_cost / 5 for _ in range(5)]
    npv_value = npv(cash_flows)
    irr_value = irr(cash_flows)
    payback = payback_period(cash_flows)
    rec, rec_text = recommendation(roi(benefits, investment), npv_value, payback, risk, adoption)
    transactions = 50_000_000
    users = 12_500
    return {
        "total_investment": investment,
        "development_investment": development_investment,
        "infrastructure_investment": infrastructure_investment,
        "llm_investment": llm_investment,
        "total_benefits": benefits,
        "net_benefits": benefits - investment - run_cost,
        "roi": roi(benefits, investment),
        "npv": npv_value,
        "irr": irr_value,
        "payback_period": payback,
        "cost_per_agent": investment / agents if agents else 0,
        "cost_per_user": investment / users,
        "cost_per_transaction": investment / transactions,
        "cost_avoidance": benefits * 0.42,
        "productivity_gain": benefits * 0.35,
        "automation_rate": adoption,
        "ai_maturity_score": maturity,
        "risk_exposure": risk,
        "recommendation": rec,
        "recommendation_text": rec_text,
        "programs": programs,
        "agents": agents,
    }


def portfolio_rows(db: Session) -> list[dict]:
    rows = []
    for agent in db.scalars(select(Agent)).all():
        investment = agent.build_cost + agent.run_cost + agent.maintenance_cost
        cash_flows = [-investment] + [agent.benefit / 5 - agent.run_cost / 5 for _ in range(5)]
        rows.append({
            "Agent": agent.name,
            "Type": agent.agent_type,
            "Build Cost": agent.build_cost,
            "Run Cost": agent.run_cost,
            "Maintenance Cost": agent.maintenance_cost,
            "Benefit": agent.benefit,
            "ROI": roi(agent.benefit, investment),
            "NPV": npv(cash_flows),
            "IRR": irr(cash_flows),
            "Payback": payback_period(cash_flows),
        })
    return rows


def trend_rows(db: Session) -> list[dict]:
    rows = []
    projections = db.scalars(select(FinancialProjection).order_by(FinancialProjection.year)).all()
    by_year: dict[int, dict[str, float]] = {}
    for item in projections:
        row = by_year.setdefault(item.year, {"Year": item.year, "Investment": 0, "Benefit": 0, "Run Cost": 0})
        row["Investment"] += item.investment
        row["Benefit"] += item.benefit
        row["Run Cost"] += item.run_cost
    for year, row in by_year.items():
        row["Net"] = row["Benefit"] - row["Investment"] - row["Run Cost"]
        rows.append(row)
    return rows


def program_options(db: Session) -> dict[str, int]:
    programs = db.execute(select(Program.id, Program.name, Engagement.client_name).join(Engagement)).all()
    return {f"{client} - {name}": program_id for program_id, name, client in programs}


def input_summary_rows(db: Session, program_id: int) -> dict[str, list[dict]]:
    costs = db.scalars(select(CostModel).where(CostModel.program_id == program_id).order_by(CostModel.id.desc()).limit(10)).all()
    benefits = db.scalars(select(BenefitModel).where(BenefitModel.program_id == program_id).order_by(BenefitModel.id.desc()).limit(10)).all()
    risks = db.scalars(select(RiskModel).where(RiskModel.program_id == program_id).order_by(RiskModel.id.desc()).limit(10)).all()
    agents = db.scalars(select(Agent).where(Agent.program_id == program_id).order_by(Agent.id.desc()).limit(10)).all()
    llm = db.scalars(select(LLMConsumption).where(LLMConsumption.program_id == program_id).order_by(LLMConsumption.id.desc()).limit(10)).all()
    infra = db.scalars(select(InfrastructureCost).where(InfrastructureCost.program_id == program_id).order_by(InfrastructureCost.id.desc()).limit(10)).all()
    return {
        "Costs": [{"Category": item.category, "Role": item.role, "Rate": item.rate, "Hours": item.hours, "Cost": item.cost} for item in costs],
        "Benefits": [{"Category": item.category, "Savings": item.savings, "Current Cost": item.current_cost, "Future Cost": item.future_cost} for item in benefits],
        "Risks": [{"Risk": item.risk_name, "Probability": item.probability, "Impact": item.impact, "Exposure": item.exposure} for item in risks],
        "Agents": [{"Agent": item.name, "Type": item.agent_type, "Build Cost": item.build_cost, "Run Cost": item.run_cost, "Benefit": item.benefit} for item in agents],
        "LLM": [{"Model": item.model_name, "Annual Cost": item.annual_cost, "Users": item.users, "Daily Requests": item.daily_requests} for item in llm],
        "Infrastructure": [{"Provider": item.provider, "Component": item.component, "Environment": item.environment, "5-Year Cost": item.five_year_cost} for item in infra],
    }


def llm_rows(db: Session) -> list[dict]:
    return [
        {
            "Program ID": item.program_id,
            "Model": item.model_name,
            "Prompt Tokens": item.prompt_tokens,
            "Completion Tokens": item.completion_tokens,
            "Users": item.users,
            "Daily Requests": item.daily_requests,
            "Growth Rate": item.growth_rate,
            "Peak Multiplier": item.peak_multiplier,
            "Prompt Price / 1K": item.prompt_price_per_1k,
            "Completion Price / 1K": item.completion_price_per_1k,
            "Annual Cost": item.annual_cost,
            "5-Year Cost": item.annual_cost * 5,
        }
        for item in db.scalars(select(LLMConsumption).order_by(LLMConsumption.id)).all()
    ]


def infrastructure_rows(db: Session) -> list[dict]:
    return [
        {
            "Program ID": item.program_id,
            "Provider": item.provider,
            "Component": item.component,
            "Environment": item.environment,
            "Monthly Cost": item.monthly_cost,
            "Annual Growth Rate": item.annual_growth_rate,
            "5-Year Cost": item.five_year_cost,
        }
        for item in db.scalars(select(InfrastructureCost).order_by(InfrastructureCost.id)).all()
    ]


def engagement_rows(db: Session) -> list[dict]:
    return [
        {
            "Client": engagement.client_name,
            "Industry": engagement.industry,
            "Region": engagement.region,
            "Program": engagement.program_name,
            "Theme": engagement.transformation_theme,
            "Sponsor": engagement.executive_sponsor,
            "Version": engagement.version,
        }
        for engagement in db.scalars(select(Engagement).order_by(Engagement.client_name)).all()
    ]

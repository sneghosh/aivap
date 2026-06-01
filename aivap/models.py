from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from aivap.db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(160), unique=True)


class Engagement(Base):
    __tablename__ = "engagements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_name: Mapped[str] = mapped_column(String(160))
    industry: Mapped[str] = mapped_column(String(80))
    region: Mapped[str] = mapped_column(String(80))
    account: Mapped[str] = mapped_column(String(120))
    engagement_manager: Mapped[str] = mapped_column(String(120))
    account_executive: Mapped[str] = mapped_column(String(120))
    client_partner: Mapped[str] = mapped_column(String(120))
    delivery_executive: Mapped[str] = mapped_column(String(120))
    program_name: Mapped[str] = mapped_column(String(180))
    business_objective: Mapped[str] = mapped_column(Text)
    transformation_theme: Mapped[str] = mapped_column(String(160))
    strategic_initiative: Mapped[str] = mapped_column(String(160))
    current_state: Mapped[str] = mapped_column(Text)
    target_state: Mapped[str] = mapped_column(Text)
    executive_sponsor: Mapped[str] = mapped_column(String(120))
    budget_owner: Mapped[str] = mapped_column(String(120))
    version: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    programs: Mapped[list["Program"]] = relationship(back_populates="engagement")


class Program(Base):
    __tablename__ = "programs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    engagement_id: Mapped[int] = mapped_column(ForeignKey("engagements.id"))
    name: Mapped[str] = mapped_column(String(180))
    description: Mapped[str] = mapped_column(Text)
    owner: Mapped[str] = mapped_column(String(120))
    maturity_score: Mapped[float] = mapped_column(Float)
    adoption_rate: Mapped[float] = mapped_column(Float)

    engagement: Mapped[Engagement] = relationship(back_populates="programs")
    agents: Mapped[list["Agent"]] = relationship(back_populates="program")


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    name: Mapped[str] = mapped_column(String(180))
    agent_type: Mapped[str] = mapped_column(String(100))
    build_cost: Mapped[float] = mapped_column(Float)
    run_cost: Mapped[float] = mapped_column(Float)
    maintenance_cost: Mapped[float] = mapped_column(Float)
    benefit: Mapped[float] = mapped_column(Float)

    program: Mapped[Program] = relationship(back_populates="agents")


class CostModel(Base):
    __tablename__ = "cost_models"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    category: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(100))
    rate: Mapped[float] = mapped_column(Float)
    hours: Mapped[float] = mapped_column(Float)
    region: Mapped[str] = mapped_column(String(80))
    seniority: Mapped[str] = mapped_column(String(80))

    @property
    def cost(self) -> float:
        return self.rate * self.hours


class BenefitModel(Base):
    __tablename__ = "benefit_models"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    category: Mapped[str] = mapped_column(String(100))
    current_time: Mapped[float] = mapped_column(Float)
    future_time: Mapped[float] = mapped_column(Float)
    frequency: Mapped[float] = mapped_column(Float)
    labor_rate: Mapped[float] = mapped_column(Float)
    current_cost: Mapped[float] = mapped_column(Float)
    future_cost: Mapped[float] = mapped_column(Float)

    @property
    def savings(self) -> float:
        productivity = max(self.current_time - self.future_time, 0) * self.frequency * self.labor_rate
        quality = max(self.current_cost - self.future_cost, 0)
        return productivity + quality


class RiskModel(Base):
    __tablename__ = "risk_models"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    risk_name: Mapped[str] = mapped_column(String(120))
    probability: Mapped[float] = mapped_column(Float)
    impact: Mapped[float] = mapped_column(Float)
    mitigation: Mapped[str] = mapped_column(Text)

    @property
    def exposure(self) -> float:
        return self.probability * self.impact


class LLMConsumption(Base):
    __tablename__ = "llm_consumption"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    model_name: Mapped[str] = mapped_column(String(100))
    prompt_tokens: Mapped[float] = mapped_column(Float)
    completion_tokens: Mapped[float] = mapped_column(Float)
    users: Mapped[float] = mapped_column(Float)
    daily_requests: Mapped[float] = mapped_column(Float)
    growth_rate: Mapped[float] = mapped_column(Float)
    peak_multiplier: Mapped[float] = mapped_column(Float)
    prompt_price_per_1k: Mapped[float] = mapped_column(Float)
    completion_price_per_1k: Mapped[float] = mapped_column(Float)

    @property
    def annual_cost(self) -> float:
        prompt = self.prompt_tokens / 1000 * self.prompt_price_per_1k
        completion = self.completion_tokens / 1000 * self.completion_price_per_1k
        return (prompt + completion) * self.users * self.daily_requests * 365 * self.peak_multiplier * (1 + self.growth_rate)


class InfrastructureCost(Base):
    __tablename__ = "infrastructure_costs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    provider: Mapped[str] = mapped_column(String(80))
    component: Mapped[str] = mapped_column(String(100))
    environment: Mapped[str] = mapped_column(String(40))
    monthly_cost: Mapped[float] = mapped_column(Float)
    annual_growth_rate: Mapped[float] = mapped_column(Float)

    @property
    def five_year_cost(self) -> float:
        return sum(self.monthly_cost * 12 * ((1 + self.annual_growth_rate) ** year) for year in range(5))


class FinancialProjection(Base):
    __tablename__ = "financial_projections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    year: Mapped[int] = mapped_column(Integer)
    investment: Mapped[float] = mapped_column(Float)
    benefit: Mapped[float] = mapped_column(Float)
    run_cost: Mapped[float] = mapped_column(Float)


class ScenarioResult(Base):
    __tablename__ = "scenario_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    scenario: Mapped[str] = mapped_column(String(80))
    roi: Mapped[float] = mapped_column(Float)
    npv: Mapped[float] = mapped_column(Float)
    payback_period: Mapped[float] = mapped_column(Float)


class ExportRecord(Base):
    __tablename__ = "exports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    engagement_id: Mapped[int] = mapped_column(ForeignKey("engagements.id"))
    export_type: Mapped[str] = mapped_column(String(40))
    file_path: Mapped[str] = mapped_column(String(260))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity: Mapped[str] = mapped_column(String(80))
    entity_id: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(80))
    actor: Mapped[str] = mapped_column(String(120))
    details: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

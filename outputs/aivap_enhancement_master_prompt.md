# Master Prompt for OpenAI Codex

## Original Build Prompt

Project name: Enterprise AI Value Assessment Platform (AIVAP).

Build a complete enterprise-grade AI Value Assessment Platform for Generative AI and Agentic AI business case development. The application must help Engagement Managers, Account Executives, Delivery Executives, Program Managers, Enterprise Architects, AI Architects, CTOs, CIOs, and CFOs evaluate and financially justify AI investments.

The application must run completely offline on Windows 11. No external services. No cloud dependencies. No external databases. Everything must run locally.

Technology stack:
- Frontend: Streamlit
- Backend: FastAPI
- Database: SQLite
- ORM: SQLAlchemy
- Visualization: Plotly
- Excel Export: OpenPyXL and XlsxWriter
- PDF Export: ReportLab
- Configuration: YAML
- Packaging: PyInstaller
- Language: Python 3.12

Application name: Enterprise AI Value Assessment Platform. Abbreviation: AIVAP.

User types:
- Engagement Manager
- Delivery Manager
- Program Manager
- Enterprise Architect
- AI Architect
- Account Executive
- CIO
- CFO
- Executive Reviewer

Application modules:
- Executive Dashboard showing Total Investment, Total Benefits, Net Benefits, ROI, NPV, IRR, Payback Period, Cost Per Agent, Cost Per User, Cost Per Transaction, Cost Avoidance, Productivity Gain, Automation Rate, and AI Maturity Score with Plotly visuals for cost trend, benefit trend, waterfall, ROI trend, NPV trend, agent portfolio, and risk matrix.
- Engagement Profile with Client Name, Industry, Region, Account, Engagement Manager, Account Executive, Client Partner, Delivery Executive, Program Name, Business Objective, Transformation Theme, Strategic Initiative, Current State, Target State, Executive Sponsor, and Budget Owner.
- Industry templates for Utilities, Banking, Insurance, Healthcare, Manufacturing, Retail, Telecom, Government, Energy, and Oil and Gas, including a Utilities template with 5 million customers, 4.5 million smart meters, enterprise-scale MDMS, 50 billion annual meter reads, $120 million annual operational cost, 1800 field workforce, 2500 contact center users, 850 IT staff, and $50 million digital transformation budget.
- Sample programs: create 50 realistic professional examples such as Agentic Outage Prediction Platform, AI Assisted Workforce Dispatch, AI Status Reporting Agent, AI Developer Productivity Agent, Knowledge Retrieval Agent, Customer Self-Service Agent, Billing Inquiry Agent, Meter Data Investigation Agent, Revenue Protection Agent, Grid Health Agent, Demand Forecasting Agent, Vegetation Management Agent, Asset Health Agent, Executive Reporting Agent, and Regulatory Compliance Agent.
- AI Program Cost Model with Business Analysis, Architecture, Security, Data Engineering, AI Engineering, Prompt Engineering, Agent Development, RAG Development, MCP Development, API Development, Testing, DevOps, Release, Hypercare, Support, and Governance. Capture Role, Rate, Hours, Cost, Region, and Seniority. Cost equals Rate times Hours.
- Seniority models: Junior, Consultant, Senior Consultant, Manager, Senior Manager, Director, Vice President, and Partner with realistic consulting rates, editable by users.
- Infrastructure Cost Calculator covering AWS, Azure, GCP, and Hybrid with compute, storage, database, vector database, networking, monitoring, security, backup, Kubernetes, API gateway, load balancer, logging, SIEM, Dev, SIT, UAT, Prod, and DR with a 5-year growth model.
- LLM Consumption Cost supporting GPT-5, GPT-4o, Claude Opus, Claude Sonnet, Gemini 2.5 Pro, Gemini Flash, Llama, and Mistral. Store pricing locally, make it editable, and capture prompt tokens, completion tokens, users, daily requests, growth percent, and peak multiplier.
- Agent Portfolio with PM Agent, Developer Agent, Knowledge Agent, Customer Service Agent, Operations Agent, Finance Agent, Utility Agent, Regulatory Agent, and Field Workforce Agent. Calculate build cost, run cost, maintenance cost, benefit, ROI, NPV, IRR, and payback.
- Benefits Model for Productivity, Quality, Cost Reduction, Risk Reduction, Revenue Enablement, Compliance Improvement, Customer Experience, Employee Experience, and Knowledge Retention. Productivity savings equals `(Current Time - Future Time) * Frequency * Labor Rate`. Quality savings equals Current Cost minus Future Cost.
- Risk Model for Compliance Failure, Outage, Cyber Incident, Human Error, and Knowledge Loss. Risk exposure equals Probability times Impact.
- Scenario Analysis with Conservative, Expected, Aggressive, Best Case, Worst Case, and Monte Carlo scenarios using sliders.
- Executive Recommendations Engine generating Green, Amber, or Red recommendations based on ROI, NPV, payback, risk, and adoption.
- Excel Export generating a CFO-grade workbook with sheets for Executive Dashboard, Assumptions, Program Profile, Development Cost, Infrastructure Cost, LLM Cost, Runtime Cost, Support Cost, Benefits, Risk, Financial Projection, ROI, Scenarios, Portfolio, and Recommendations with professional formatting, named ranges, charts, conditional formatting, protected formulas, and executive branding.
- PDF Export generating a 10-15 page executive summary covering Program Overview, Investment, Benefits, ROI, NPV, IRR, Risks, Recommendations, Charts, and Executive Commentary.

Database tables:
- users
- engagements
- programs
- agents
- cost_models
- benefit_models
- risk_models
- financial_projections
- scenario_results
- exports
- audit_log

Sample data:
- 50 engagements
- 50 AI programs
- 200 agents
- 1000 cost records
- 1000 benefit records
- 1000 risk records

All sample data must be executive-grade consulting examples, not toy examples, using realistic utility, energy, insurance, banking, telecom, and manufacturing transformations.

UI requirements:
- Professional Capgemini-style executive dashboard
- Dark blue and white theme
- Responsive layout
- Sidebar navigation
- Search
- Filters
- Saved assessments
- Versioning
- Audit trail

Deliverable:
- Complete production-ready codebase
- Folder structure
- Backend
- Frontend
- SQLite schema
- Models
- Services
- Calculators
- Dashboard
- Charts
- Excel Export
- PDF Export
- Sample Data Seeder
- Configuration
- requirements.txt
- README.md
- Installation Guide
- PyInstaller Packaging Script

The solution must run locally on Windows 11 without any external dependency other than Python packages installed through requirements.txt.

## Enhancement Prompt

Enhance AIVAP so enterprise teams can create and edit assessments inside the app instead of relying only on seeded sample data.

Add a proper Assessment Input module in Streamlit with local forms for:
- Assessment profile and program details
- Cost model records
- Benefit model records
- Risk model records
- LLM consumption assumptions
- Infrastructure cost assumptions
- Agent portfolio records

Persist all user inputs into local SQLite using SQLAlchemy. Keep Excel as an export artifact, not the primary operating model. The intended operating flow is:

`User input forms -> SQLite database -> calculations -> dashboard -> Excel/PDF export`

The dashboard must recalculate from the locally saved inputs. Seeded data should remain available only as starter/sample data. The app must still run offline on Windows 11 with no external services, no cloud dependencies, and no external database.

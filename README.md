# Enterprise AI Value Assessment Platform (AIVAP)

AIVAP is an offline Windows-ready assessment platform for building enterprise GenAI and agentic AI business cases. It includes a Streamlit executive UI, FastAPI backend, SQLite persistence, deterministic sample data, financial calculators, Plotly visualizations, Excel exports, and PDF executive summaries.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m aivap.seed
streamlit run streamlit_app.py
```

Optional API:

```powershell
uvicorn aivap.api:app --reload
```

## Included Modules

- Executive Dashboard
- Assessment Input
- Engagement Profile
- Industry Templates
- AI Program Cost Model
- Infrastructure Cost Calculator
- LLM Consumption Cost
- Agent Portfolio
- Benefits Model
- Scenario Analysis
- Executive Recommendations Engine
- Excel and PDF Export
- Audit-ready SQLite schema

## Operating Model

AIVAP uses SQLite as the local source of truth. Teams create and edit assessments in the Streamlit **Assessment Input** module, and those inputs feed the dashboard calculations and exports.

```text
User input forms -> SQLite database -> calculations -> dashboard -> Excel/PDF export
```

Excel workbooks are CFO-grade exports. They are not required as the operating engine.

## Packaging

Build local Windows executables with:

```powershell
.\scripts\build_windows.ps1
```

The packaged app still uses local SQLite and bundled configuration files. No external services or cloud databases are required.

# AIVAP Installation Guide

## Prerequisites

- Windows 11
- Python 3.12
- Local permissions to install Python packages

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m aivap.seed
```

## Run Streamlit

```powershell
streamlit run streamlit_app.py
```

## Run FastAPI

```powershell
uvicorn aivap.api:app --host 127.0.0.1 --port 8000
```

## Data Location

The default SQLite database is created at:

```text
data/aivap.db
```

Change this in `config/app.yaml`.

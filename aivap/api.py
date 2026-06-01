from pathlib import Path

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from aivap.db import get_session, init_db
from aivap.exports import export_excel, export_pdf
from aivap.services import dashboard_metrics, engagement_rows, portfolio_rows, trend_rows

app = FastAPI(title="Enterprise AI Value Assessment Platform", version="1.0.0")


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "offline": True}


@app.get("/dashboard")
def dashboard(db: Session = Depends(get_session)) -> dict:
    return dashboard_metrics(db)


@app.get("/engagements")
def engagements(db: Session = Depends(get_session)) -> list[dict]:
    return engagement_rows(db)


@app.get("/portfolio")
def portfolio(db: Session = Depends(get_session)) -> list[dict]:
    return portfolio_rows(db)


@app.get("/trends")
def trends(db: Session = Depends(get_session)) -> list[dict]:
    return trend_rows(db)


@app.post("/exports/excel")
def make_excel(db: Session = Depends(get_session)) -> dict:
    path = export_excel(db, Path("outputs/aivap_cfo_workbook.xlsx"))
    return {"file": str(path)}


@app.post("/exports/pdf")
def make_pdf(db: Session = Depends(get_session)) -> dict:
    path = export_pdf(db, Path("outputs/aivap_executive_summary.pdf"))
    return {"file": str(path)}

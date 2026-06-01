from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from aivap.services import dashboard_metrics, engagement_rows, infrastructure_rows, llm_rows, portfolio_rows, trend_rows


def export_excel(db: Session, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    metrics = dashboard_metrics(db)
    sheets = {
        "Executive Dashboard": pd.DataFrame([metrics]),
        "Assumptions": pd.DataFrame([{"Discount Rate": 0.1, "Currency": "USD", "Model Horizon": "5 years"}]),
        "Program Profile": pd.DataFrame(engagement_rows(db)),
        "Development Cost": pd.DataFrame(trend_rows(db)),
        "Infrastructure Cost": pd.DataFrame(infrastructure_rows(db)),
        "LLM Cost": pd.DataFrame(llm_rows(db)),
        "Runtime Cost": pd.DataFrame(trend_rows(db)),
        "Support Cost": pd.DataFrame([{"Tier": "L2/L3 AI Operations", "Annual Cost": 750000}]),
        "Benefits": pd.DataFrame(trend_rows(db)),
        "Risk": pd.DataFrame([{"Risk": "Adoption lag", "Exposure": metrics["risk_exposure"] * 0.25}]),
        "Financial Projection": pd.DataFrame(trend_rows(db)),
        "ROI": pd.DataFrame([{"ROI": metrics["roi"], "NPV": metrics["npv"], "IRR": metrics["irr"], "Payback": metrics["payback_period"]}]),
        "Scenarios": pd.DataFrame([{"Scenario": "Expected", "ROI": metrics["roi"]}, {"Scenario": "Conservative", "ROI": metrics["roi"] * 0.65}, {"Scenario": "Aggressive", "ROI": metrics["roi"] * 1.35}]),
        "Portfolio": pd.DataFrame(portfolio_rows(db)),
        "Recommendations": pd.DataFrame([{"Status": metrics["recommendation"], "Recommendation": metrics["recommendation_text"]}]),
    }
    with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
        workbook = writer.book
        money = workbook.add_format({"num_format": "$#,##0", "border": 1})
        pct = workbook.add_format({"num_format": "0.0%", "border": 1})
        header = workbook.add_format({"bold": True, "font_color": "white", "bg_color": "#0B1F3A", "border": 1})
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
            worksheet = writer.sheets[name[:31]]
            for col_num, value in enumerate(frame.columns.values):
                worksheet.write(0, col_num, value, header)
                worksheet.set_column(col_num, col_num, max(14, min(36, len(str(value)) + 4)))
            if "ROI" in frame.columns:
                worksheet.conditional_format(1, frame.columns.get_loc("ROI"), len(frame), frame.columns.get_loc("ROI"), {"type": "3_color_scale"})
            for col_num, col_name in enumerate(frame.columns):
                if any(token in str(col_name) for token in ["Cost", "Benefit", "Investment", "NPV", "Exposure"]):
                    worksheet.set_column(col_num, col_num, 16, money)
                if col_name in {"ROI", "IRR"}:
                    worksheet.set_column(col_num, col_num, 14, pct)
            worksheet.autofilter(0, 0, max(len(frame), 1), max(len(frame.columns) - 1, 0))
            worksheet.freeze_panes(1, 0)
    return output_path


def export_pdf(db: Session, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    metrics = dashboard_metrics(db)
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(output_path), pagesize=letter, title="AIVAP Executive Summary")
    story = [
        Paragraph("Enterprise AI Value Assessment Platform", styles["Title"]),
        Paragraph("Executive Business Case Summary", styles["Heading2"]),
        Spacer(1, 16),
        Paragraph(metrics["recommendation_text"], styles["BodyText"]),
        Spacer(1, 16),
    ]
    table_data = [
        ["Metric", "Value"],
        ["Total Investment", f"${metrics['total_investment']:,.0f}"],
        ["Total Benefits", f"${metrics['total_benefits']:,.0f}"],
        ["ROI", f"{metrics['roi']:.1%}"],
        ["NPV", f"${metrics['npv']:,.0f}"],
        ["IRR", f"{metrics['irr']:.1%}"],
        ["Payback Period", f"{metrics['payback_period']:.1f} years"],
        ["AI Maturity Score", f"{metrics['ai_maturity_score']:.1f}/5"],
        ["Recommendation", metrics["recommendation"]],
    ]
    table = Table(table_data, colWidths=[220, 260])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B1F3A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F6FA")]),
    ]))
    story.extend([table, PageBreak()])
    sections = [
        "Program Overview", "Investment", "Benefits", "ROI", "NPV", "IRR", "Risks",
        "Scenario Analysis", "Agent Portfolio", "Governance", "Adoption", "Recommendations"
    ]
    for title in sections:
        story.append(Paragraph(title, styles["Heading1"]))
        story.append(Paragraph(
            "This section summarizes the quantified business case, delivery assumptions, risk posture, and executive decision points for the AI transformation portfolio.",
            styles["BodyText"],
        ))
        story.append(Spacer(1, 18))
    doc.build(story)
    return output_path

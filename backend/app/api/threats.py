from flask import Blueprint
from sqlalchemy import select

from app.db import SessionLocal
from app.verification.gate import evaluate
from app.models import Report, ReportCve, VerificationHistory

bp = Blueprint("threats", __name__, url_prefix="/api")


@bp.get("/threats")
def threats():
    items = {}
    with SessionLocal() as session:
        links = select(ReportCve, Report).join(Report, Report.id == ReportCve.report_id)
        for link, report in session.execute(links):
            item = items.setdefault(link.cve_id, {
                "cve_id": link.cve_id, "claims": {}, "articles": []})
            item["articles"].append({
                "title": report.title, "url": report.url, "evidence": link.evidence})

        latest = (select(VerificationHistory)
                  .distinct(VerificationHistory.cve_id, VerificationHistory.claim)
                  .order_by(VerificationHistory.cve_id, VerificationHistory.claim,
                            VerificationHistory.checked_at.desc()))
        for row in session.scalars(latest):
            if row.cve_id in items:
                items[row.cve_id]["claims"][row.claim] = {
                    "status": row.status, "reason": row.reason,
                    "evidence": row.evidence,
                    "checked_at": row.checked_at.isoformat()}

    def exploited_first(item):
        status = item["claims"].get("exploited", {}).get("status")
        return (status != "VERIFIED", item["cve_id"])

    for item in items.values():
        item["publication"] = evaluate(item)
    return {"threats": sorted(items.values(), key=exploited_first)}

from flask import Blueprint
from sqlalchemy import select

from app.db import SessionLocal
from app.models import Report, ReportTechnique

bp = Blueprint("mitre", __name__, url_prefix="/api")


@bp.get("/techniques")
def techniques():
    query = (select(ReportTechnique, Report)
             .join(Report, Report.id == ReportTechnique.report_id)
             .order_by(ReportTechnique.technique_id))
    with SessionLocal() as session:
        return {"techniques": [{
            "id": t.technique_id, "name": t.name, "tactics": t.tactics,
            "evidence": t.evidence, "title": r.title, "url": r.url,
        } for t, r in session.execute(query)]}

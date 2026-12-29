from flask import Blueprint
from sqlalchemy import select

from app.db import SessionLocal
from app.models import Ioc, Report

bp = Blueprint("iocs", __name__, url_prefix="/api")


@bp.get("/iocs")
def iocs():
    query = (select(Ioc, Report).join(Report, Report.id == Ioc.report_id)
             .order_by(Report.published_at.desc()))
    with SessionLocal() as session:
        return {"iocs": [{
            "type": i.type, "value": i.raw, "evidence": i.evidence,
            "title": r.title, "url": r.url,
        } for i, r in session.execute(query)]}

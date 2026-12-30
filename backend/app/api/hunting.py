from flask import Blueprint
from sqlalchemy import select

from app.agents.hunting import build
from app.db import SessionLocal
from app.models import Ioc, Report

bp = Blueprint("hunting", __name__, url_prefix="/api")


@bp.get("/hunting")
def hunting():
    groups = {}
    query = (select(Ioc, Report).join(Report, Report.id == Ioc.report_id)
             .where(Ioc.type.in_(["ipv4", "ipv6"])))
    with SessionLocal() as session:
        for ioc, report in session.execute(query):
            g = groups.setdefault(report.id, [report.title, report.url, [], ""])
            g[2].append(ioc.value)
            g[3] += " " + ioc.evidence
    return {"hunts": [build(*g) for g in groups.values()]}

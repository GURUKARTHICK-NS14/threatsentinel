import time

from sqlalchemy import ForeignKey, String, Text, select
from sqlalchemy.orm import Mapped, mapped_column

from app.agents.claims import clean
from app.collectors.fulltext import CVE
from app.db import Base, SessionLocal, engine
from app.models import Report, ReportCve, Source
from app.verification.history import verify_and_save


def run(limit=30):
    Base.metadata.create_all(engine, tables=[ReportCve.__table__])
    found = set()
    with SessionLocal.begin() as session:
        query = (select(Report).join(Source, Source.id == Report.source_id)
                 .where(Source.source_type == "vendor_research")
                 .order_by(Report.published_at.desc()).limit(limit))
        for report in session.scalars(query):
            text = clean(report.content)
            seen = set()
            for match in CVE.finditer(text):
                cve_id = match.group().upper()
                if cve_id in seen:
                    continue
                seen.add(cve_id)
                found.add(cve_id)
                first = max(0, match.start() - 150)
                session.merge(ReportCve(
                    report_id=report.id, cve_id=cve_id,
                    evidence=text[first:match.end() + 150]))

    for cve_id in sorted(found):
        print(f"\n{cve_id}")
        try:
            verify_and_save(cve_id)
        except Exception as error:
            print("FAILED -", error)
        time.sleep(6)
    print(f"\nChecked {len(found)} CVEs")


if __name__ == "__main__":
    run()

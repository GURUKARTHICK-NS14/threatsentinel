import sys
from datetime import datetime

from app.db import SessionLocal
from app.models import VerificationHistory
from app.verification.cve_check import check


def verify_and_save(cve_id):
    cve_id = cve_id.strip().upper()
    result = check(cve_id)
    with SessionLocal.begin() as session:
        for claim in ("exists", "exploited"):
            status, reason = result[claim]
            session.add(VerificationHistory(
                cve_id=cve_id, claim=claim, status=status, reason=reason,
                evidence=result["evidence"],
                checked_at=datetime.fromisoformat(result["checked_at"]),
            ))
            print(claim, status, "-", reason)


if __name__ == "__main__":
    verify_and_save(sys.argv[1])

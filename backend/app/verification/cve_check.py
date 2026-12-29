import json
import sys
from datetime import datetime, timezone

import requests
from sqlalchemy import select

from app.collectors import cisa_kev, nvd
from app.db import SessionLocal
from app.models import Report
from app.verification.rules import decide


def check(cve_id):
    cve_id = cve_id.strip().upper()
    nvd_url = f"https://nvd.nist.gov/vuln/detail/{cve_id}"
    kev_url = f"{cisa_kev.FEED}#{cve_id}"
    with SessionLocal() as session:
        def load(url):
            row = session.scalar(select(Report).where(Report.url == url))
            return json.loads(row.content) if row else None
        nvd_record, kev_record = load(nvd_url), load(kev_url)

    if nvd_record is None:  # local DB has only recently changed CVEs
        response = requests.get(nvd.API, params={"cveId": cve_id}, timeout=60)
        response.raise_for_status()
        found = response.json()["vulnerabilities"]
        nvd_record = found[0]["cve"] if found else None

    result = decide(nvd_record, kev_record)
    result["evidence"] = [url for url, record in
                          ((nvd_url, nvd_record), (kev_url, kev_record)) if record]
    result["checked_at"] = datetime.now(timezone.utc).isoformat()
    return result


if __name__ == "__main__":
    print(json.dumps(check(sys.argv[1]), indent=2))

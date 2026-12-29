import hashlib
import json
from datetime import datetime, timezone

import requests
from sqlalchemy import select

from app.db import SessionLocal
from app.models import Report, Source

FEED = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"


def collect():
    response = requests.get(FEED, timeout=30, allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200:
        raise RuntimeError(f"Unexpected status {response.status_code}")
    items = response.json()["vulnerabilities"]

    new = updated = 0
    with SessionLocal.begin() as session:
        source = session.scalar(select(Source).where(Source.name == "CISA KEV"))
        if source is None:
            source = Source(name="CISA KEV", domain="cisa.gov", source_type="government")
            session.add(source)
            session.flush()

        existing = {
            r.url: r
            for r in session.scalars(select(Report).where(Report.source_id == source.id))
        }
        for item in items:
            url = f"{FEED}#{item['cveID']}"
            content = json.dumps(item, sort_keys=True)
            digest = hashlib.sha256(content.encode()).hexdigest()
            report = existing.get(url)
            if report is None:
                added = datetime.fromisoformat(item["dateAdded"])
                session.add(Report(
                    source_id=source.id,
                    title=f"{item['cveID']}: {item['vulnerabilityName']}",
                    url=url,
                    content=content,
                    content_hash=digest,
                    published_at=added.replace(tzinfo=timezone.utc),
                ))
                new += 1
            elif report.content_hash != digest:
                report.content, report.content_hash = content, digest
                updated += 1

    print(f"Fetched: {len(items)}  New: {new}  Updated: {updated}")


if __name__ == "__main__":
    collect()

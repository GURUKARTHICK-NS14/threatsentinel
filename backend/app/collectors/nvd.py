import hashlib
import json
import os
import time
from datetime import datetime, timedelta, timezone

import requests
from sqlalchemy import select

from app.db import SessionLocal
from app.models import Report, Source

API = "https://services.nvd.nist.gov/rest/json/cves/2.0"


def fetch(days=7):
    key = os.getenv("NVD_API_KEY")
    headers = {"apiKey": key} if key else {}
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    params = {
        "lastModStartDate": start.isoformat(timespec="milliseconds"),
        "lastModEndDate": end.isoformat(timespec="milliseconds"),
        "resultsPerPage": 2000,
        "startIndex": 0,
    }
    items = []
    while True:
        response = requests.get(API, params=params, headers=headers,
                                timeout=60, allow_redirects=False)
        response.raise_for_status()
        if response.status_code != 200:
            raise RuntimeError(f"Unexpected status {response.status_code}")
        data = response.json()
        items += [v["cve"] for v in data["vulnerabilities"]]
        params["startIndex"] += data["resultsPerPage"]
        if params["startIndex"] >= data["totalResults"] or not data["resultsPerPage"]:
            return items
        time.sleep(6)


def collect():
    items = fetch()
    new = updated = 0
    with SessionLocal.begin() as session:
        source = session.scalar(select(Source).where(Source.name == "NVD"))
        if source is None:
            source = Source(name="NVD", domain="nvd.nist.gov", source_type="government")
            session.add(source)
            session.flush()

        for item in items:
            url = f"https://nvd.nist.gov/vuln/detail/{item['id']}"
            content = json.dumps(item, sort_keys=True)
            digest = hashlib.sha256(content.encode()).hexdigest()
            report = session.scalar(select(Report).where(Report.url == url))
            if report is None:
                published = datetime.fromisoformat(item["published"])
                if published.tzinfo is None:  # assumed UTC
                    published = published.replace(tzinfo=timezone.utc)
                session.add(Report(
                    source_id=source.id, title=item["id"], url=url,
                    content=content, content_hash=digest, published_at=published,
                ))
                new += 1
            elif report.content_hash != digest:
                report.content, report.content_hash = content, digest
                updated += 1

    print(f"Fetched: {len(items)}  New: {new}  Updated: {updated}")


if __name__ == "__main__":
    collect()

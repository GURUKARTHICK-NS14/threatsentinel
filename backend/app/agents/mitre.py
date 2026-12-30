import json
import re
from pathlib import Path

import requests
from sqlalchemy import select

from app.agents.claims import clean
from app.db import Base, SessionLocal, engine
from app.models import Report, ReportTechnique, Source

URL = ("https://raw.githubusercontent.com/mitre-attack/attack-stix-data/"
       "master/enterprise-attack/enterprise-attack.json")
CACHE = Path("data/enterprise-attack.json")
ID = re.compile(r"\bT\d{4}(?:\.\d{3})?\b")


def parse(bundle):
    techniques = {}
    for o in bundle["objects"]:
        if (o.get("type") != "attack-pattern" or o.get("revoked")
                or o.get("x_mitre_deprecated")):
            continue
        for ref in o.get("external_references", []):
            if ref.get("source_name") == "mitre-attack":
                tactics = ", ".join(p["phase_name"] for p in o.get("kill_chain_phases", []))
                techniques[ref["external_id"]] = (o["name"], tactics)
    return techniques


def load():
    if not CACHE.exists():
        CACHE.parent.mkdir(exist_ok=True)
        r = requests.get(URL, timeout=300, allow_redirects=False)
        r.raise_for_status()
        CACHE.write_bytes(r.content)
    return parse(json.loads(CACHE.read_text(encoding="utf-8")))


def run():
    Base.metadata.create_all(engine)
    known, linked, rejected = load(), 0, set()
    with SessionLocal.begin() as session:
        query = (select(Report).join(Source, Source.id == Report.source_id)
                 .where(Source.source_type == "vendor_research"))
        for report in session.scalars(query):
            text, seen = clean(report.content), set()
            for m in ID.finditer(text):
                tid = m.group()
                if tid not in known:
                    rejected.add(tid)
                elif tid not in seen:
                    seen.add(tid)
                    name, tactics = known[tid]
                    session.merge(ReportTechnique(
                        report_id=report.id, technique_id=tid, name=name, tactics=tactics,
                        evidence=text[max(0, m.start() - 100):m.end() + 100]))
                    linked += 1
    print("Known:", len(known), " Linked:", linked, " Rejected:", sorted(rejected))


if __name__ == "__main__":
    run()

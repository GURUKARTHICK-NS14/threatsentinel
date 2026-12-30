import json
import sys
from pathlib import Path

from sqlalchemy import select

from app.agents.claims import clean
from app.agents.iocs import classify, extract
from app.agents.mitre import ID, load
from app.collectors.fulltext import CVE
from app.db import SessionLocal
from app.models import Report, Source

GOLD = Path("../eval/gold.json")


def predict(text, known):
    return {"cves": {c.upper() for c in CVE.findall(text)},
            "iocs": {value for _, value in extract(text)},
            "techniques": {t for t in ID.findall(text) if t in known}}


def normalise(kind, value):
    value = value.strip()
    if kind != "iocs":
        return value.upper()
    result = classify(value)
    return result[1] if result else value.lower()


def template():
    if GOLD.exists():
        sys.exit("gold.json already exists; not overwriting")
    query = (select(Report).join(Source, Source.id == Report.source_id)
             .where(Source.source_type == "vendor_research")
             .order_by(Report.published_at.desc()).limit(5))
    with SessionLocal() as session:
        rows = [{"id": r.id, "url": r.url, "done": False,
                 "cves": [], "iocs": [], "techniques": []}
                for r in session.scalars(query)]
    GOLD.parent.mkdir(exist_ok=True)
    GOLD.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print("Created", GOLD)


def score():
    rows = [r for r in json.loads(GOLD.read_text(encoding="utf-8-sig")) if r["done"]]
    known = load()
    totals = {k: [0, 0, 0] for k in ("cves", "iocs", "techniques")}
    with SessionLocal() as session:
        for row in rows:
            found = predict(clean(session.get(Report, row["id"]).content), known)
            for kind, t in totals.items():
                truth = {normalise(kind, v) for v in row[kind]}
                t[0] += len(found[kind] & truth)
                t[1] += len(found[kind] - truth)
                t[2] += len(truth - found[kind])
                for v in found[kind] ^ truth:
                    print("  mismatch", row["id"], kind, v)
    print("Labelled articles:", len(rows))
    for kind, (tp, fp, fn) in totals.items():
        precision = f"{tp / (tp + fp):.2f}" if tp + fp else "n/a"
        recall = f"{tp / (tp + fn):.2f}" if tp + fn else "n/a"
        print(f"{kind}: precision {precision}  recall {recall}  (TP {tp}, FP {fp}, FN {fn})")


if __name__ == "__main__":
    template() if sys.argv[1:] == ["template"] else score()

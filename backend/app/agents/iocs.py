import ipaddress
import re

from sqlalchemy import select

from app.agents.claims import clean
from app.db import Base, SessionLocal, engine
from app.models import Ioc, Report, Source

HASHES = {32: "md5", 40: "sha1", 64: "sha256"}


def classify(token):
    if len(token) in HASHES and re.fullmatch(r"[0-9a-fA-F]+", token) and not token.isdigit():
        return HASHES[len(token)], token.lower()
    low = token.lower()
    if not (low.startswith("hxxp") or "[.]" in token or "(.)" in token):
        return None
    value = token.replace("[.]", ".").replace("(.)", ".").replace("[:]", ":")
    value = re.sub(r"^hxxp", "http", value, flags=re.IGNORECASE)
    if value.lower().startswith(("http://", "https://")):
        return "url", value
    try:
        return f"ipv{ipaddress.ip_address(value).version}", value
    except ValueError:
        pass
    if re.fullmatch(r"([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}", value):
        return "domain", value.lower()
    return None


def extract(text):
    found = {}
    for match in re.finditer(r"\S+", text):
        raw = match.group().strip(".,;:\"'<>\u201c\u201d\u2018\u2019").lstrip("(").rstrip(")")
        result = classify(raw)
        if result and result not in found:
            context = text[max(0, match.start() - 100):match.end() + 100]
            found[result] = (raw, context)
    return found


def run():
    Base.metadata.create_all(engine)
    total = 0
    with SessionLocal.begin() as session:
        query = (select(Report).join(Source, Source.id == Report.source_id)
                 .where(Source.source_type == "vendor_research"))
        for report in session.scalars(query):
            for (kind, value), (raw, context) in extract(clean(report.content)).items():
                session.merge(Ioc(report_id=report.id, type=kind, value=value,
                                  raw=raw, evidence=context))
                total += 1
    print("IOCs linked:", total)


if __name__ == "__main__":
    run()

from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

MAX_AGE = timedelta(days=7)


def hosts(claim):
    return {urlsplit(u).hostname for u in claim.get("evidence", [])}


def evaluate(item, now=None):
    now = now or datetime.now(timezone.utc)
    exists = item["claims"].get("exists", {})
    exploited = item["claims"].get("exploited", {})
    held = []
    if exists.get("status") != "VERIFIED":
        held.append("CVE existence not verified")
    elif not hosts(exists) & {"nvd.nist.gov", "www.cisa.gov"}:
        held.append("No authoritative evidence")
    if not any(item["cve_id"] in a["evidence"].upper() for a in item["articles"]):
        held.append("No article evidence mentions this CVE")
    checked = exists.get("checked_at")
    if not checked or now - datetime.fromisoformat(checked) > MAX_AGE:
        held.append("Verification is missing or stale")
    return {
        "published": not held,
        "held_reasons": held,
        "actively_exploited": not held and exploited.get("status") == "VERIFIED"
        and "www.cisa.gov" in hosts(exploited),
    }

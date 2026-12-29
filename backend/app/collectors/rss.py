import hashlib
from datetime import datetime, timezone
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import feedparser
import requests
from sqlalchemy import select

from app.db import SessionLocal
from app.models import Report, Source

FEEDS = {
    "Cisco Talos": "https://blog.talosintelligence.com/rss/",
    "Unit 42": "https://unit42.paloaltonetworks.com/feed/",
    "Microsoft Security": "https://www.microsoft.com/en-us/security/blog/feed/",
}
ALLOWED = {urlsplit(u).hostname for u in FEEDS.values()}


def download(url):
    for _ in range(4):
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.hostname not in ALLOWED:
            raise ValueError(f"Blocked URL: {url}")
        r = requests.get(url, timeout=30, allow_redirects=False,
                         headers={"User-Agent": "ThreatSentinel/0.1"})
        if r.is_redirect:
            url = urljoin(url, r.headers["Location"])
            continue
        r.raise_for_status()
        return r.content
    raise ValueError("Too many redirects")


def normalise(url):
    p = urlsplit(url)
    query = urlencode([(k, v) for k, v in parse_qsl(p.query) if not k.startswith("utm_")])
    return urlunsplit((p.scheme, p.netloc.lower(), p.path, query, ""))


def collect_feed(name, feed_url):
    entries = feedparser.parse(download(feed_url)).entries
    new = 0
    with SessionLocal.begin() as session:
        source = session.scalar(select(Source).where(Source.name == name))
        if source is None:
            source = Source(name=name, domain=urlsplit(feed_url).hostname,
                            source_type="vendor_research")
            session.add(source)
            session.flush()
        for e in entries:
            title, link = e.get("title"), e.get("link")
            if not title or not link:
                continue
            url = normalise(link)
            text = e.get("summary", "")
            digest = hashlib.sha256(f"{title}\n{text}".lower().encode()).hexdigest()
            same = select(Report.id).where(
                (Report.url == url) | (Report.content_hash == digest))
            if session.scalar(same.limit(1)):
                continue
            t = e.get("published_parsed")
            session.add(Report(
                source_id=source.id, title=title, url=url, content=text,
                content_hash=digest,
                published_at=datetime(*t[:6], tzinfo=timezone.utc) if t else None,
            ))
            new += 1
    print(f"{name}: fetched {len(entries)}, new {new}")


def collect():
    for name, url in FEEDS.items():
        try:
            collect_feed(name, url)
        except Exception as error:
            print(f"{name}: FAILED - {error}")


if __name__ == "__main__":
    collect()

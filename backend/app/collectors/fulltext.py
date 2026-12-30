import re

from bs4 import BeautifulSoup
from sqlalchemy import select

from app.collectors.rss import download
from app.db import SessionLocal
from app.models import Report, Source

CVE = re.compile(r"CVE-\d{4}-\d{4,}", re.IGNORECASE)


RELATED = re.compile(r"(January|February|March|April|May|June|July|August|September|"
                     r"October|November|December) \d{1,2} \d+ min read")


def cut_related(text):
    match = RELATED.search(text, 1000)  # skip the article's own header
    return text[:match.start()] if match else text


def article_text(page):
    soup = BeautifulSoup(page, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "aside"]):
        tag.decompose()
    for tag in soup(["span", "a", "strong", "em", "b", "i", "code", "u", "font", "mark"]):
        tag.unwrap()
    soup.smooth()
    blocks = [" ".join(n.get_text(" ").split())
              for n in soup.find_all(["article", "main"])]
    return cut_related(max(blocks, key=len, default=""))


def run(limit=5):
    with SessionLocal.begin() as session:
        query = (select(Report).join(Source, Source.id == Report.source_id)
                 .where(Source.source_type == "vendor_research")
                 .order_by(Report.published_at.desc()).limit(limit))
        for report in session.scalars(query):
            try:
                text = article_text(download(report.url))
            except Exception as error:
                print("FAILED", report.url, error)
                continue
            if len(text) > 1000:
                report.content = text
            cves = sorted({c.upper() for c in CVE.findall(text)})
            print(f"\n{report.title}\nchars: {len(text)}  CVEs: {cves}")


if __name__ == "__main__":
    run()

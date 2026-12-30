from app.agents import claims, iocs, mitre
from app.agents.graph import build
from app.collectors import cisa_kev, fulltext, nvd, rss
from app.db import Base, SessionLocal, engine
from app.models import AgentLog
from app.verification import link

STEPS = [("kev", cisa_kev.collect), ("nvd", nvd.collect), ("rss", rss.collect),
         ("fulltext", fulltext.run), ("claims", claims.run), ("verify", link.run),
         ("iocs", iocs.run), ("mitre", mitre.run)]


def log(name, started, error):
    print(f"== {name}: {'FAILED ' + error if error else 'OK'}")
    with SessionLocal.begin() as session:
        session.add(AgentLog(agent=name, started_at=started, error=error))


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    result = build(STEPS, log).invoke({"failed": []})
    print("Failed steps:", result["failed"] or "none")

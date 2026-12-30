# ThreatSentinel AI

Evidence-driven threat intelligence platform. Verification decisions come from
fixed Python rules, not from an LLM.

## Features
- Collects from CISA KEV, NVD, Cisco Talos, Unit 42 and Microsoft Security
- Checks CVE existence and exploitation as separate claims, with history
- Publication gate that holds weak or stale findings
- Extracts defanged IOCs and written MITRE ATT&CK IDs
- Drafts Sentinel, Splunk and Sigma hunting queries (not tested on real logs)
- React dashboard: Threats, IOC Explorer, Hunting, MITRE ATT&CK
- Claim extraction with a local LLM (Ollama, qwen3:4b), quote-checked

## Stack
Python, Flask, SQLAlchemy, PostgreSQL, Celery, Redis, React, Vite, Tailwind, Docker

## Setup (Windows PowerShell)
Needs Docker Desktop, Python, Node.js. Copy `.env.example` to `.env` and set a password.

```powershell
docker compose up -d
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python init_db.py
```

Collect and analyse (in order):

```powershell
.\.venv\Scripts\python -m app.collectors.cisa_kev
.\.venv\Scripts\python -m app.collectors.nvd
.\.venv\Scripts\python -m app.collectors.rss
.\.venv\Scripts\python -m app.collectors.fulltext
.\.venv\Scripts\python -m app.verification.link
.\.venv\Scripts\python -m app.agents.iocs
.\.venv\Scripts\python -m app.agents.mitre
.\.venv\Scripts\python run.py
```

In a second terminal: `cd frontend`, `npm install`, `npm run dev`.

Tests (from `backend`): `.\.venv\Scripts\python -m unittest discover -s tests`

## Evaluation
On a 5-article development set, extraction matched all manual labels:
CVEs 4/4, IOCs 24/24, ATT&CK IDs 16/16.
The code was tuned on these articles and all IOCs come from one of them,
so this is not a general accuracy figure. Verification decisions are not yet evaluated.

Held-out article (n=1, code unchanged): IOC extraction matched 51, with 1 extra
and 0 missed (precision 0.98, recall 1.00). Manual labels were incomplete at first
and were completed from the article after seeing system output, so this was not blind.
Host artifacts (paths, registry keys, tasks, mutexes) are not extracted.

A split-tag extraction bug found by this test was fixed afterwards; this article
now counts as development data.

## Limitations
- No authentication; run on localhost only
- Scheduled collection covers CISA KEV and NVD only
- IOC extraction misses indicators that are not defanged (except file hashes)

## Not yet built
LangGraph agent orchestration, semantic duplicate detection, JWT login,
conversational hunting assistant



# Revic Context Orchestrator (Demo)

A minimal, production-inspired demo that ingests **multi-source GTM-style data**, unifies entities, builds a **context graph**, and exposes simple **planner/executor orchestration** via a small FastAPI service.

> Goal: show patterns Revic cares about — multi-source ingestion, tenant isolation, event-driven orchestration, graph-shaped context, and measurable outcomes — in a tidy, runnable repo.

---

## 🔧 Stack
- Python 3.10+
- FastAPI (service), Uvicorn (ASGI server)
- Pandas (ingestion/transform), sqlite3 (storage)
- networkx (context graph)
- pytest (tests)

## 🗂️ Repo Structure
```
revic-context-orchestrator-demo/
├─ app/
│  ├─ main.py              # FastAPI app & endpoints
│  ├─ ingest.py            # Ingestion + unification into sqlite
│  ├─ orchestrator.py      # Planner/Executor toy orchestration
│  └─ context_graph.py     # Build graph from unified tables
├─ data/
│  ├─ accounts.csv
│  └─ interactions.csv
├─ tests/
│  └─ test_dedupe.py
├─ requirements.txt
├─ .gitignore
├─ LICENSE
└─ README.md
```

## ▶️ Quickstart
```bash
# 1) Create a virtual env
python -m venv .venv && source .venv/bin/activate   # (Windows: .venv\Scripts\activate)

# 2) Install deps
pip install -r requirements.txt

# 3) Run API
uvicorn app.main:app --reload

# 4) Open docs
# http://127.0.0.1:8000/docs
```

## 🧪 Run tests
```bash
pytest -q
```

## 🔁 Demo Flow
1. `POST /ingest/run` → loads CSVs from `data/`, normalizes, dedupes by email, and writes to sqlite (`/tmp/context.db`).
2. `POST /orchestrate/run` → simple planner/executor that emits actions from interactions (e.g., escalate negative sentiment).
3. `GET /context/{email}` → returns unified profile + recent interactions + recommended action.
4. `GET /graph/metrics` → returns basic graph metrics (nodes, edges, components).

## 🧱 Architecture (Mermaid)
```mermaid
flowchart LR
  A[CSV/API Sources] -->|ingest| B[Normalize + Deduplicate]
  B -->|unify| C[(SQLite)]
  C -->|build| D[Context Graph (networkx)]
  D -->|query| E[FastAPI Endpoints]
  C -->|events| F[Planner → Executor]
  F -->|actions| E
```
- **Tenant isolation** (demo): tables carry a `tenant_id`; all queries require a tenant parameter.
- **Outcomes** (demo): `/orchestrate/run` returns counts like actions created per tenant.

## 📈 What to highlight in your 2–3 min video
- What problem this solves (reduce context switching; unify messy GTM data).
- The orchestration pattern (planner → executor → tool/action).
- Graph metrics & sample action output.
- How this would scale (Postgres, Kafka, K8s, proper evals, SLOs).

## ⚖️ Legal
No proprietary code. Synthetic demo data only. Licensed MIT.

from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from .ingest import run_ingest, get_context_by_email
from .orchestrator import run_orchestration
from .context_graph import graph_metrics

app = FastAPI(title="Revic Context Orchestrator (Demo)", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ingest/run")
def ingest_run(tenant_id: str = Query(..., description="Tenant identifier")):
    count = run_ingest(tenant_id=tenant_id)
    return {"status": "ok", "rows_written": count, "tenant_id": tenant_id}

@app.post("/orchestrate/run")
def orchestrate_run(tenant_id: str = Query(..., description="Tenant identifier")):
    result = run_orchestration(tenant_id=tenant_id)
    return {"status": "ok", "actions_created": result, "tenant_id": tenant_id}

@app.get("/context/{email}")
def context_lookup(email: str, tenant_id: str = Query(...)):
    ctx = get_context_by_email(email=email, tenant_id=tenant_id)
    if not ctx:
        raise HTTPException(status_code=404, detail="Not found")
    return ctx

@app.get("/graph/metrics")
def graph_metrics_endpoint(tenant_id: str = Query(...)):
    metrics = graph_metrics(tenant_id=tenant_id)
    return metrics

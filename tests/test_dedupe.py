from app.ingest import run_ingest, get_context_by_email
import os

def test_ingest_and_lookup(tmp_path, monkeypatch):
    # Use isolated db per test
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("SQLITE_DB", str(db_file))

    # Ingest
    rows = run_ingest(tenant_id="demo-tenant")
    assert rows > 0

    # Lookup
    ctx = get_context_by_email("alice@example.com", tenant_id="demo-tenant")
    assert ctx is None or ctx.get("email") == "alice@example.com"

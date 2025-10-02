import sqlite3, os
import pandas as pd

DB_PATH = os.getenv("SQLITE_DB", "/tmp/context.db")

def _conn():
    return sqlite3.connect(DB_PATH)

def run_ingest(tenant_id: str) -> int:
    # Load CSVs
    accounts = pd.read_csv(os.path.join(os.path.dirname(__file__), '..', 'data', 'accounts.csv'))
    inter = pd.read_csv(os.path.join(os.path.dirname(__file__), '..', 'data', 'interactions.csv'))

    # Normalize
    accounts['email_norm'] = accounts['email'].str.strip().str.lower()
    inter['email_norm'] = inter['email'].str.strip().str.lower()

    # Deduplicate by email (keep last)
    accounts = accounts.sort_values('updated_at').drop_duplicates('email_norm', keep='last')

    # Attach tenant
    accounts['tenant_id'] = tenant_id
    inter['tenant_id'] = tenant_id

    # Write to sqlite
    with _conn() as con:
        accounts.to_sql('accounts', con, if_exists='append', index=False)
        inter.to_sql('interactions', con, if_exists='append', index=False)

        # Simple unified view (materialized for demo)
        q = f"""
        CREATE TABLE IF NOT EXISTS unified AS
        SELECT a.tenant_id, a.account_id, a.name, a.email_norm, a.plan, a.mrr, i.channel, i.sentiment, i.occurred_at
        FROM accounts a
        LEFT JOIN interactions i
        ON a.email_norm = i.email_norm AND a.tenant_id = i.tenant_id;
        """
        con.executescript(q)

        # Return rows written
        cur = con.execute("SELECT COUNT(*) FROM unified WHERE tenant_id = ?", (tenant_id,))
        (count,) = cur.fetchone()

    return int(count)

def get_context_by_email(email: str, tenant_id: str):
    email_norm = email.strip().lower()
    with _conn() as con:
        cur = con.execute("""
            SELECT a.account_id, a.name, a.email_norm, a.plan, a.mrr,
                   i.channel, i.sentiment, i.occurred_at
            FROM accounts a
            LEFT JOIN interactions i
            ON a.email_norm = i.email_norm AND a.tenant_id = i.tenant_id
            WHERE a.email_norm = ? AND a.tenant_id = ?
            ORDER BY i.occurred_at DESC
            LIMIT 5
        """, (email_norm, tenant_id))
        rows = cur.fetchall()

    if not rows:
        return None

    # Latest row summary
    latest = rows[0]
    return {
        "account_id": latest[0],
        "name": latest[1],
        "email": latest[2],
        "plan": latest[3],
        "mrr": latest[4],
        "recent_interactions": [
            {"channel": r[5], "sentiment": r[6], "occurred_at": r[7]} for r in rows if r[5] is not None
        ]
    }

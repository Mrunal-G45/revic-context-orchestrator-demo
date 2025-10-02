from typing import List, Dict
import sqlite3

DB_PATH = "/tmp/context.db"

def _conn():
    return sqlite3.connect(DB_PATH)

def _planner(rows) -> List[Dict]:
    """Very simple rules-based planner:
    - If last sentiment is 'negative' -> escalate ticket
    - If 'neutral' -> schedule follow-up
    - If 'positive' -> trigger adoption nudge
    """
    actions = []
    for (tenant_id, account_id, email_norm, sentiment) in rows:
        if sentiment == 'negative':
            actions.append({"account_id": account_id, "tool": "escalate_ticket", "args": {"priority": "high"}})
        elif sentiment == 'neutral':
            actions.append({"account_id": account_id, "tool": "schedule_followup", "args": {"days": 3}})
        else:
            actions.append({"account_id": account_id, "tool": "send_adoption_nudge", "args": {"pack": "tips"}})
    return actions

def _executor(actions: List[Dict]) -> int:
    # For demo, we just count them. In real world, call tools/integrations (Jira, Slack, Email, CRM).
    return len(actions)

def run_orchestration(tenant_id: str) -> int:
    with _conn() as con:
        # Pull most recent interaction per account
        cur = con.execute("""
            WITH ranked AS (
              SELECT tenant_id, account_id, email_norm, sentiment, occurred_at,
                     ROW_NUMBER() OVER (PARTITION BY tenant_id, account_id ORDER BY occurred_at DESC) AS rn
              FROM unified
              WHERE tenant_id = ? AND sentiment IS NOT NULL
            )
            SELECT tenant_id, account_id, email_norm, sentiment
            FROM ranked WHERE rn = 1
        """, (tenant_id,))
        rows = cur.fetchall()

    actions = _planner(rows)
    created = _executor(actions)
    return created

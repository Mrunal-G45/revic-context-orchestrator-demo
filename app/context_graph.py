import sqlite3
import networkx as nx

DB_PATH = "/tmp/context.db"

def _conn():
    return sqlite3.connect(DB_PATH)

def graph_metrics(tenant_id: str):
    with _conn() as con:
        cur = con.execute("""
            SELECT account_id, email_norm, channel, sentiment
            FROM unified
            WHERE tenant_id = ?
        """, (tenant_id,))
        rows = cur.fetchall()

    G = nx.Graph()
    for account_id, email_norm, channel, sentiment in rows:
        if account_id is None or email_norm is None:
            continue
        G.add_node(email_norm, type='contact')
        G.add_node(account_id, type='account')
        G.add_edge(account_id, email_norm, rel='owns')
        if channel:
            chan_node = f"channel:{channel}"
            G.add_node(chan_node, type='channel')
            G.add_edge(email_norm, chan_node, rel='interacted', sentiment=sentiment or 'unknown')

    comps = list(nx.connected_components(G))
    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "components": len(comps),
        "sample_component_size": len(comps[0]) if comps else 0
    }

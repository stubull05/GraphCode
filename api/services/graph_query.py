import sqlite3
from pathlib import Path

_DB = str(Path(__file__).parent.parent.parent / "indexing" / "graph_store" / "graph.sqlite")


def _conn():
    return sqlite3.connect(_DB)


def get_calls(function_name: str) -> dict:
    conn = _conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT from_node, to_node, type FROM edges WHERE from_node LIKE ?",
        (f"%{function_name}%",),
    )
    rows = cur.fetchall()
    conn.close()
    return {
        "function": function_name,
        "calls": [{"from": r[0], "to": r[1], "type": r[2]} for r in rows],
    }


def trace_calls(function_name: str, max_depth: int = 10) -> dict:
    conn = _conn()
    cur = conn.cursor()

    cur.execute("SELECT id FROM nodes WHERE name LIKE ?", (f"%{function_name}%",))
    start_ids = [row[0] for row in cur.fetchall()]

    visited = set()
    queue = [(nid, 0) for nid in start_ids]
    trace = []

    while queue:
        node_id, depth = queue.pop(0)
        if node_id in visited or depth >= max_depth:
            continue
        visited.add(node_id)
        cur.execute("SELECT to_node, type FROM edges WHERE from_node = ?", (node_id,))
        for to_node, edge_type in cur.fetchall():
            trace.append({"from": node_id, "to": to_node, "type": edge_type, "depth": depth})
            if to_node not in visited:
                queue.append((to_node, depth + 1))

    conn.close()
    return {"start": function_name, "trace": trace}


def search_nodes(query: str, limit: int = 50,
                 language: str | None = None, project_id: str | None = None) -> dict:
    conn = _conn()
    cur = conn.cursor()
    conditions = ["name LIKE ?"]
    params: list = [f"%{query}%"]
    if language:
        conditions.append("language = ?")
        params.append(language)
    if project_id:
        conditions.append("project_id = ?")
        params.append(project_id)
    params.append(limit)
    sql = (
        "SELECT id, name, type, project_id, file_path, language "
        "FROM nodes WHERE " + " AND ".join(conditions) + " LIMIT ?"
    )
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return {
        "query": query,
        "results": [
            {"id": r[0], "name": r[1], "type": r[2],
             "project_id": r[3], "file_path": r[4], "language": r[5]}
            for r in rows
        ],
    }


def get_graph(project_id: str | None = None) -> dict:
    conn = _conn()
    cur = conn.cursor()

    conditions = []
    params: list = []
    if project_id:
        conditions.append("project_id = ?")
        params.append(project_id)

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    cur.execute(
        f"SELECT id, name, type, project_id, file_path, language FROM nodes {where}",
        params,
    )
    node_rows = cur.fetchall()

    node_ids = {r[0] for r in node_rows}

    if project_id:
        cur.execute(
            "SELECT from_node, to_node, type FROM edges "
            "WHERE from_node LIKE ? OR to_node LIKE ?",
            (f"{project_id}:%", f"{project_id}:%"),
        )
    else:
        cur.execute("SELECT from_node, to_node, type FROM edges")
    edge_rows = cur.fetchall()

    conn.close()
    return {
        "nodes": [
            {
                "id": r[0],
                "label": r[1],
                "type": r[2],
                "project_id": r[3],
                "file_path": r[4],
                "language": r[5],
            }
            for r in node_rows
        ],
        "edges": [
            {"from": r[0], "to": r[1], "type": r[2]}
            for r in edge_rows
        ],
    }


def get_all_projects() -> dict:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT project_id, path FROM projects ORDER BY project_id")
    rows = cur.fetchall()
    conn.close()
    return {"projects": [{"project_id": r[0], "path": r[1]} for r in rows]}

import re

_LANG = "sql"

_RE_TABLE = re.compile(
    r'\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:TEMP(?:ORARY)?\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?'
    r'(?:[\w.]+\.)?([A-Za-z_][\w]*)',
    re.I,
)
_RE_VIEW = re.compile(
    r'\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:TEMP(?:ORARY)?\s+)?VIEW\s+'
    r'(?:[\w.]+\.)?([A-Za-z_][\w]*)',
    re.I,
)
_RE_PROC = re.compile(
    r'\bCREATE\s+(?:OR\s+REPLACE\s+)?PROCEDURE\s+(?:[\w.]+\.)?([A-Za-z_][\w]*)',
    re.I,
)
_RE_FUNC = re.compile(
    r'\bCREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+(?:[\w.]+\.)?([A-Za-z_][\w]*)',
    re.I,
)
_RE_INDEX = re.compile(
    r'\bCREATE\s+(?:UNIQUE\s+)?INDEX\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z_][\w]*)',
    re.I,
)
# References in FROM / JOIN (edges)
_RE_FROM = re.compile(r'\bFROM\s+(?:[\w.]+\.)?([A-Za-z_][\w]*)', re.I)
_RE_JOIN = re.compile(r'\bJOIN\s+(?:[\w.]+\.)?([A-Za-z_][\w]*)', re.I)
# INSERT INTO
_RE_INSERT = re.compile(r'\bINSERT\s+(?:OR\s+\w+\s+)?INTO\s+(?:[\w.]+\.)?([A-Za-z_][\w]*)', re.I)


def _node(nid, name, ntype, project_id, file_path):
    return {"id": nid, "name": name, "type": ntype,
            "project_id": project_id, "file_path": file_path, "language": _LANG}


def extract(file_path: str, project_id: str) -> tuple[list, list]:
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
    except OSError:
        return [], []

    # Strip comments
    source = re.sub(r'--[^\n]*', '', source)
    source = re.sub(r'/\*.*?\*/', '', source, flags=re.S)

    nodes: list[dict] = []
    edges: list[dict] = []
    seen: set[str] = set()
    defined: set[str] = set()

    def add_node(name: str, ntype: str):
        nid = f"{project_id}:{name}"
        if nid not in seen:
            seen.add(nid)
            defined.add(name.lower())
            nodes.append(_node(nid, name, ntype, project_id, file_path))

    for m in _RE_TABLE.finditer(source):
        add_node(m.group(1), "table")
    for m in _RE_VIEW.finditer(source):
        add_node(m.group(1), "view")
    for m in _RE_PROC.finditer(source):
        add_node(m.group(1), "procedure")
    for m in _RE_FUNC.finditer(source):
        add_node(m.group(1), "function")
    for m in _RE_INDEX.finditer(source):
        add_node(m.group(1), "index")

    # Edges: table references
    skip = {"dual", "information_schema", "pg_catalog", "sys"}
    for pattern, etype in [(_RE_FROM, "from"), (_RE_JOIN, "join"), (_RE_INSERT, "inserts")]:
        for m in pattern.finditer(source):
            name = m.group(1)
            if name.lower() not in skip:
                edges.append({
                    "from": f"{project_id}:{file_path}",
                    "to": f"{project_id}:{name}",
                    "type": etype,
                })

    return nodes, edges

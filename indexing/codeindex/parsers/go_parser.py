import re

_LANG = "go"

# Top-level functions: func Name(
_RE_FUNC = re.compile(r'^func\s+([A-Za-z_][\w]*)\s*\(', re.M)
# Methods: func (recv Type) Name(
_RE_METHOD = re.compile(r'^func\s+\([^)]+\)\s+([A-Za-z_][\w]*)\s*\(', re.M)
# Type declarations: type Name struct / type Name interface
_RE_TYPE = re.compile(r'^type\s+([A-Za-z_][\w]*)\s+(?:struct|interface)', re.M)
# Import paths
_RE_IMPORT = re.compile(r'"([^"]+)"', re.M)
_RE_IMPORT_BLOCK = re.compile(r'import\s*\(([^)]+)\)', re.S)
_RE_IMPORT_SINGLE = re.compile(r'^import\s+"([^"]+)"', re.M)


def _node(nid, name, ntype, project_id, file_path):
    return {"id": nid, "name": name, "type": ntype,
            "project_id": project_id, "file_path": file_path, "language": _LANG}


def extract(file_path: str, project_id: str) -> tuple[list, list]:
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
    except OSError:
        return [], []

    nodes: list[dict] = []
    edges: list[dict] = []
    seen: set[str] = set()

    def add_node(name: str, ntype: str):
        nid = f"{project_id}:{name}"
        if nid not in seen:
            seen.add(nid)
            nodes.append(_node(nid, name, ntype, project_id, file_path))

    for m in _RE_FUNC.finditer(source):
        add_node(m.group(1), "function")
    for m in _RE_METHOD.finditer(source):
        add_node(m.group(1), "method")
    for m in _RE_TYPE.finditer(source):
        add_node(m.group(1), "type")

    # Collect imports from import blocks and single imports
    imports: list[str] = []
    for block in _RE_IMPORT_BLOCK.finditer(source):
        imports.extend(_RE_IMPORT.findall(block.group(1)))
    imports.extend(_RE_IMPORT_SINGLE.findall(source))
    for imp in imports:
        edges.append({
            "from": f"{project_id}:{file_path}",
            "to": f"{project_id}:{imp}",
            "type": "imports",
        })

    return nodes, edges

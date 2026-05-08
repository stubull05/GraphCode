import re

_LANG = "typescript"

# Named function declarations: function name() / async function name()
_RE_FUNC = re.compile(
    r'(?:^|[\n;{])\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?'
    r'function\s*\*?\s*([A-Za-z_$][\w$]*)\s*[(<]',
    re.M,
)
# Arrow / const functions: const name = () => or const name = async () =>
_RE_ARROW = re.compile(
    r'(?:^|[\n;])\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*'
    r'=\s*(?:async\s+)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>',
    re.M,
)
# Class declarations
_RE_CLASS = re.compile(
    r'(?:^|[\n;])\s*(?:export\s+(?:default\s+)?)?(?:abstract\s+)?'
    r'class\s+([A-Za-z_$][\w$]*)',
    re.M,
)
# Interface declarations
_RE_IFACE = re.compile(
    r'(?:^|[\n;])\s*(?:export\s+)?interface\s+([A-Za-z_$][\w$]*)',
    re.M,
)
# Type alias
_RE_TYPE = re.compile(
    r'(?:^|[\n;])\s*(?:export\s+)?type\s+([A-Za-z_$][\w$]*)\s*[=<]',
    re.M,
)
# Class methods (indented, with parens)
_RE_METHOD = re.compile(
    r'^\s{2,}(?:(?:public|private|protected|static|async|override|abstract|readonly)\s+)*'
    r'([A-Za-z_$][\w$]*)\s*\(',
    re.M,
)
# Import paths (for edges)
_RE_IMPORT = re.compile(
    r'''(?:import|from)\s+['"]([^'"]+)['"]''',
    re.M,
)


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
    for m in _RE_ARROW.finditer(source):
        add_node(m.group(1), "function")
    for m in _RE_CLASS.finditer(source):
        add_node(m.group(1), "class")
    for m in _RE_IFACE.finditer(source):
        add_node(m.group(1), "interface")
    for m in _RE_TYPE.finditer(source):
        add_node(m.group(1), "type")
    for m in _RE_METHOD.finditer(source):
        name = m.group(1)
        if name not in {"if", "for", "while", "switch", "catch", "return"}:
            add_node(name, "method")

    for m in _RE_IMPORT.finditer(source):
        path = m.group(1)
        if not path.startswith("."):
            continue  # only local imports as edges
        target_id = f"{project_id}:{path}"
        edges.append({"from": f"{project_id}:{file_path}", "to": target_id, "type": "imports"})

    return nodes, edges

import re

_LANG = "csharp"

_ACCESS = r'(?:public|private|protected|internal|file)\s+'
_MOD = r'(?:(?:static|abstract|virtual|override|sealed|async|partial|readonly|new|extern)\s+)*'

_RE_CLASS = re.compile(
    r'(?:^|[\n;{}])\s*(?:' + _ACCESS + r')?' + _MOD +
    r'(?:class|struct|record)\s+([A-Za-z_][\w]*)',
    re.M,
)
_RE_IFACE = re.compile(
    r'(?:^|[\n;{}])\s*(?:' + _ACCESS + r')?' + _MOD +
    r'interface\s+([A-Za-z_][\w]*)',
    re.M,
)
_RE_ENUM = re.compile(
    r'(?:^|[\n;{}])\s*(?:' + _ACCESS + r')?' +
    r'enum\s+([A-Za-z_][\w]*)',
    re.M,
)
_RE_METHOD = re.compile(
    r'(?:^|[\n;{}])\s*(?:' + _ACCESS + r')' + _MOD +
    r'(?:[\w<>\[\],\s]+?)\s+([A-Za-z_][\w]*)\s*\(',
    re.M,
)
_RE_USING = re.compile(r'^using\s+([\w.]+)\s*;', re.M)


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

    for m in _RE_CLASS.finditer(source):
        add_node(m.group(1), "class")
    for m in _RE_IFACE.finditer(source):
        add_node(m.group(1), "interface")
    for m in _RE_ENUM.finditer(source):
        add_node(m.group(1), "enum")
    for m in _RE_METHOD.finditer(source):
        name = m.group(1)
        if name not in {"if", "for", "while", "switch", "catch", "return", "new"}:
            add_node(name, "method")

    for m in _RE_USING.finditer(source):
        ns = m.group(1)
        edges.append({
            "from": f"{project_id}:{file_path}",
            "to": f"{project_id}:{ns}",
            "type": "using",
        })

    return nodes, edges

import re

_LANG = "cpp"

# Function definitions: ReturnType name( ... ) { (at file or class scope)
_RE_FUNC = re.compile(
    r'(?:^|[\n}])\s*'
    r'(?:(?:inline|static|virtual|explicit|constexpr|nodiscard)\s+)*'
    r'(?:[\w:*&<>,\s]+?)\s+'
    r'(?:[\w:]+::)?([A-Za-z_][\w]*)\s*\([^;)]*\)\s*(?:const\s*)?(?:noexcept\s*)?(?:override\s*)?[{]',
    re.M,
)
# Class / struct definitions
_RE_CLASS = re.compile(
    r'(?:^|[\n;{}])\s*(?:class|struct)\s+([A-Za-z_][\w]*)\s*'
    r'(?:final\s*)?(?::[^{]+)?\s*\{',
    re.M,
)
# Enum definitions
_RE_ENUM = re.compile(
    r'(?:^|[\n;{}])\s*enum\s+(?:class\s+)?([A-Za-z_][\w]*)',
    re.M,
)
# #include edges
_RE_INCLUDE = re.compile(r'#\s*include\s+[<"]([^>"]+)[>"]')


def _node(nid, name, ntype, project_id, file_path):
    return {"id": nid, "name": name, "type": ntype,
            "project_id": project_id, "file_path": file_path, "language": _LANG}


def extract(file_path: str, project_id: str) -> tuple[list, list]:
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
    except OSError:
        return [], []

    # Strip line comments and block comments to reduce false positives
    source_stripped = re.sub(r'//[^\n]*', '', source)
    source_stripped = re.sub(r'/\*.*?\*/', '', source_stripped, flags=re.S)

    nodes: list[dict] = []
    edges: list[dict] = []
    seen: set[str] = set()

    _SKIP = {
        "if", "for", "while", "switch", "catch", "return", "sizeof",
        "alignof", "decltype", "operator",
    }

    def add_node(name: str, ntype: str):
        if name in _SKIP:
            return
        nid = f"{project_id}:{name}"
        if nid not in seen:
            seen.add(nid)
            nodes.append(_node(nid, name, ntype, project_id, file_path))

    for m in _RE_CLASS.finditer(source_stripped):
        add_node(m.group(1), "class")
    for m in _RE_ENUM.finditer(source_stripped):
        add_node(m.group(1), "enum")
    for m in _RE_FUNC.finditer(source_stripped):
        add_node(m.group(1), "function")

    for m in _RE_INCLUDE.finditer(source):
        edges.append({
            "from": f"{project_id}:{file_path}",
            "to": f"{project_id}:{m.group(1)}",
            "type": "includes",
        })

    return nodes, edges

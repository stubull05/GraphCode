import re

_LANG = "html"

# Element IDs
_RE_ID = re.compile(r'\bid\s*=\s*["\']([A-Za-z][\w-]*)["\']', re.I)
# Custom elements / components (tag names with hyphens = web components)
_RE_CUSTOM = re.compile(r'<([a-z][\w]*-[\w-]+)', re.I)
# Script src
_RE_SCRIPT = re.compile(r'<script[^>]+src\s*=\s*["\']([^"\']+)["\']', re.I)
# Link href (stylesheets)
_RE_LINK = re.compile(r'<link[^>]+rel\s*=\s*["\']stylesheet["\'][^>]+href\s*=\s*["\']([^"\']+)["\']', re.I)
# Anchor hrefs (internal)
_RE_ANCHOR = re.compile(r'<a[^>]+href\s*=\s*["\'](?!https?://)([^"\'#]+)["\']', re.I)
# Form actions
_RE_FORM = re.compile(r'<form[^>]+(?:id\s*=\s*["\']([^"\']+)["\']|action\s*=\s*["\']([^"\']+)["\'])', re.I)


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

    for m in _RE_ID.finditer(source):
        add_node(m.group(1), "element_id")
    for m in _RE_CUSTOM.finditer(source):
        add_node(m.group(1), "web_component")
    for m in _RE_FORM.finditer(source):
        name = m.group(1) or m.group(2)
        if name:
            add_node(name.strip("/"), "form")

    for m in _RE_SCRIPT.finditer(source):
        edges.append({"from": f"{project_id}:{file_path}",
                      "to": f"{project_id}:{m.group(1)}", "type": "script_src"})
    for m in _RE_LINK.finditer(source):
        edges.append({"from": f"{project_id}:{file_path}",
                      "to": f"{project_id}:{m.group(1)}", "type": "stylesheet"})
    for m in _RE_ANCHOR.finditer(source):
        target = m.group(1).strip()
        if target:
            edges.append({"from": f"{project_id}:{file_path}",
                          "to": f"{project_id}:{target}", "type": "links_to"})

    return nodes, edges

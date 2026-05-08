import re

_LANG = "yaml"

# Top-level keys (service names, job names, stage names, step names)
_RE_TOP_KEY = re.compile(r'^([A-Za-z_][\w-]*):\s*$', re.M)
# Named jobs/services in CI config patterns
_RE_NAMED = re.compile(
    r'^\s{2}([A-Za-z_][\w-]*):\s*$',
    re.M,
)
# Docker image references
_RE_IMAGE = re.compile(r'image\s*:\s*["\']?([^\s"\'#\n]+)', re.I)
# Environment variable keys
_RE_ENV_KEY = re.compile(r'^\s+([A-Z][A-Z0-9_]{2,})\s*[:=]', re.M)
# Service ports
_RE_PORT = re.compile(r'''["']?(\d+):(\d+)["']?''')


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

    _SKIP_KEYS = {
        "version", "services", "volumes", "networks", "configs", "secrets",
        "jobs", "steps", "on", "env", "with", "uses", "run", "name",
        "image", "ports", "depends_on", "environment", "build", "command",
        "entrypoint", "healthcheck", "restart", "args", "context",
    }

    def add_node(name: str, ntype: str):
        if name in _SKIP_KEYS:
            return
        nid = f"{project_id}:{name}"
        if nid not in seen:
            seen.add(nid)
            nodes.append(_node(nid, name, ntype, project_id, file_path))

    # Top-level keys as config blocks (services, jobs, stages)
    for m in _RE_TOP_KEY.finditer(source):
        key = m.group(1)
        if key not in _SKIP_KEYS:
            add_node(key, "config_block")

    # 2-space indented keys = named services/jobs
    for m in _RE_NAMED.finditer(source):
        add_node(m.group(1), "service")

    # Docker image references as edges
    for m in _RE_IMAGE.finditer(source):
        img = m.group(1).split(":")[0]
        edges.append({
            "from": f"{project_id}:{file_path}",
            "to": f"{project_id}:{img}",
            "type": "uses_image",
        })

    return nodes, edges

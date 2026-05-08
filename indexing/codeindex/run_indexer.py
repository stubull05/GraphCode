import os
from pathlib import Path

from indexing.codeindex.parsers import extract, SUPPORTED_EXTENSIONS
from indexing.graph_store.db import get_conn, init_db

_REPO_ROOT = Path(__file__).parent.parent.parent
_DEFAULT_PROJECTS_DIR = str(_REPO_ROOT / "projects")

_IGNORED_DIRS = {
    "__pycache__", "node_modules", ".git", ".tox", ".venv", "venv",
    ".mypy_cache", ".pytest_cache", "dist", "build", ".next", ".nuxt",
    "target", "bin", "obj", "Binaries", "Intermediate", "DerivedDataCache",
    "Saved",
}

_PROJECT_MARKERS = {
    "requirements.txt", "setup.py", "setup.cfg", "pyproject.toml",
    "package.json", "Cargo.toml", "Makefile", "makefile", "CMakeLists.txt",
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "go.mod", "pom.xml", "build.gradle",
}
_PROJECT_EXTENSIONS = {".sln", ".uproject", ".csproj"}


def save_file(conn, file_path: str, nodes: list, edges: list):
    cur = conn.cursor()
    cur.execute("SELECT id FROM nodes WHERE file_path = ?", (file_path,))
    old_ids = [row[0] for row in cur.fetchall()]
    for nid in old_ids:
        cur.execute("DELETE FROM edges WHERE from_node = ?", (nid,))
    cur.execute("DELETE FROM nodes WHERE file_path = ?", (file_path,))

    for n in nodes:
        cur.execute(
            "INSERT OR REPLACE INTO nodes "
            "(id, name, type, project_id, file_path, language) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (n["id"], n["name"], n["type"], n["project_id"],
             n["file_path"], n.get("language")),
        )
    for e in edges:
        cur.execute(
            "INSERT OR IGNORE INTO edges (from_node, to_node, type) VALUES (?, ?, ?)",
            (e["from"], e["to"], e["type"]),
        )
    conn.commit()


def index_path(project_path: str, project_id: str):
    """Index all supported files in project_path and register the project."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT OR IGNORE INTO projects (project_id, path) VALUES (?, ?)",
        (project_id, project_path),
    )
    conn.commit()
    conn.close()

    total_nodes = total_edges = 0
    for root, dirs, files in os.walk(project_path):
        dirs[:] = [d for d in dirs
                   if d not in _IGNORED_DIRS and not d.startswith(".")]
        for f in files:
            ext = Path(f).suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue
            path = os.path.join(root, f)
            nodes, edges = extract(path, project_id)
            if not nodes and not edges:
                continue
            conn = get_conn()
            save_file(conn, path, nodes, edges)
            conn.close()
            total_nodes += len(nodes)
            total_edges += len(edges)

    print(f"[Indexer] {project_id}: {total_nodes} nodes, {total_edges} edges")


def _is_container_dir(path: Path) -> bool:
    """True if this directory groups multiple independent sub-projects."""
    if (path / ".git").is_dir():
        return False
    for child in path.iterdir():
        if child.is_file():
            if child.name in _PROJECT_MARKERS or child.suffix in _PROJECT_EXTENSIONS:
                return False
    return any(
        sub.is_dir() and (sub / ".git").is_dir()
        for sub in path.iterdir()
    )


def discover_projects(base_path: str) -> list[str]:
    """Return project directories under base_path.

    Container dirs (no .git, no project markers, but subdirs have .git)
    are expanded one level so each sub-project is returned separately.
    """
    base = Path(base_path)
    if not base.is_dir():
        print(f"[Indexer] Base path does not exist: {base_path}")
        return []
    results = []
    for entry in sorted(base.iterdir()):
        if not entry.is_dir():
            continue
        name = entry.name
        if name.startswith(".") or name.startswith("$") or name in _IGNORED_DIRS:
            continue
        if _is_container_dir(entry):
            print(f"[Indexer] Container folder detected: {name} — indexing subdirectories as separate projects")
            for sub in sorted(entry.iterdir()):
                sname = sub.name
                if (sub.is_dir()
                        and not sname.startswith(".")
                        and not sname.startswith("$")
                        and sname not in _IGNORED_DIRS):
                    results.append(str(sub))
        else:
            results.append(str(entry))
    return results


def is_indexed(project_id: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM projects WHERE project_id = ?", (project_id,))
    found = cur.fetchone() is not None
    conn.close()
    return found


def auto_index(base_path: str):
    """Index all unindexed projects under base_path."""
    init_db()
    projects = discover_projects(base_path)
    for project_path in projects:
        project_id = Path(project_path).name
        if is_indexed(project_id):
            print(f"[AutoIndex] Already indexed, skipping: {project_id}")
        else:
            print(f"[AutoIndex] Indexing new project: {project_id}")
            index_path(project_path, project_id)
    print(f"[AutoIndex] Done. {len(projects)} project(s) scanned.")


def run():
    """Legacy entry point: index the built-in projects directory."""
    auto_index(_DEFAULT_PROJECTS_DIR)


if __name__ == "__main__":
    run()

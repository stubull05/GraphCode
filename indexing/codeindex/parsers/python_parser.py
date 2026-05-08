import ast

_LANG = "python"


def extract(file_path: str, project_id: str) -> tuple[list, list]:
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
        tree = ast.parse(source)
    except (OSError, SyntaxError):
        return [], []

    nodes: list[dict] = []
    edges: list[dict] = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue

        ntype = "class" if isinstance(node, ast.ClassDef) else "function"
        nid = f"{project_id}:{node.name}"
        nodes.append({
            "id": nid, "name": node.name, "type": ntype,
            "project_id": project_id, "file_path": file_path, "language": _LANG,
        })

        if ntype == "function":
            for child in ast.walk(node):
                if child is node:
                    continue
                if isinstance(child, ast.Call):
                    callee = None
                    if isinstance(child.func, ast.Name):
                        callee = child.func.id
                    elif isinstance(child.func, ast.Attribute):
                        callee = child.func.attr
                    if callee:
                        edges.append({
                            "from": nid,
                            "to": f"{project_id}:{callee}",
                            "type": "calls",
                        })

    return nodes, edges

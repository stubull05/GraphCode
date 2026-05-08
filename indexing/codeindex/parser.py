import ast


def extract(file_path: str, project_id: str):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            source = f.read()
        tree = ast.parse(source)
    except (OSError, SyntaxError):
        return [], []

    nodes = []
    edges = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        func_id = f"{project_id}:{node.name}"
        nodes.append({
            "id": func_id,
            "name": node.name,
            "type": "function",
            "project_id": project_id,
            "file_path": file_path,
        })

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
                        "from": func_id,
                        "to": f"{project_id}:{callee}",
                        "type": "calls",
                    })

    return nodes, edges

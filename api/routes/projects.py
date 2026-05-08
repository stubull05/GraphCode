from pathlib import Path

from fastapi import APIRouter, Query, HTTPException

from api.services.graph_query import get_all_projects

router = APIRouter()


@router.get("/projects")
def list_projects():
    return get_all_projects()


@router.get("/index")
def index(path: str = Query(..., description="Absolute path to a project directory")):
    from indexing.codeindex.run_indexer import index_path
    from indexing.codeindex.watcher import _start_project_watcher

    target = Path(path)
    if not target.is_dir():
        raise HTTPException(status_code=400, detail=f"Not a directory: {path}")

    project_id = target.name
    index_path(str(target), project_id)
    _start_project_watcher(str(target), project_id)
    return {"status": "indexed", "project_id": project_id, "path": str(target)}

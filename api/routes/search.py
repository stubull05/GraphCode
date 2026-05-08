from fastapi import APIRouter
from api.services.graph_query import search_nodes
from typing import Optional

router = APIRouter()


@router.get("/search")
def search(query: str, limit: int = 50,
           language: Optional[str] = None,
           project_id: Optional[str] = None):
    return search_nodes(query, limit, language, project_id)

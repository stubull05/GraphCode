from fastapi import APIRouter
from typing import Optional

from api.services.graph_query import get_graph

router = APIRouter()


@router.get("/graph/full")
def graph_full():
    return get_graph()


@router.get("/graph")
def graph_filtered(project_id: Optional[str] = None):
    return get_graph(project_id)

from fastapi import APIRouter
from api.services.graph_query import trace_calls

router = APIRouter()


@router.get("/trace")
def trace(function: str, max_depth: int = 10):
    return trace_calls(function, max_depth)

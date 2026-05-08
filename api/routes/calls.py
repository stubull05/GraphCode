from fastapi import APIRouter
from api.services.graph_query import get_calls

router = APIRouter()


@router.get("/calls")
def calls(function: str):
    return get_calls(function)

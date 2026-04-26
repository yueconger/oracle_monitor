from fastapi import APIRouter, Query
from backend.database import get_top_sql

router = APIRouter(prefix="/api/sql", tags=["SQL Analysis"])

@router.get("/top")
async def top_sql(limit: int = Query(20, description="返回条数")):
    return get_top_sql(limit)

from fastapi import APIRouter
from backend.database import get_active_sessions

router = APIRouter(prefix="/api/sessions", tags=["Sessions"])

@router.get("/active")
async def active_sessions():
    return get_active_sessions()

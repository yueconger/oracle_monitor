from fastapi import APIRouter
from backend.database import get_recent_metrics, get_metric_time_series, get_wait_events_latest

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/summary")
async def summary():
    return get_recent_metrics()

@router.get("/time-series")
async def time_series(metric: str = "Database CPU Time Ratio", minutes: int = 10):
    data = get_metric_time_series(metric, minutes)
    return [{"time": t, "value": v} for t, v in data]

@router.get("/wait-events")
async def wait_events():
    data = get_wait_events_latest()
    return [{"event": e, "value": v} for e, v in data]

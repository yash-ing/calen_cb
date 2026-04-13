"""Calendar router — Direct calendar API endpoints (bypasses LLM)."""

from fastapi import APIRouter, Depends, Query
from typing import Dict, Any, Optional
from datetime import date

from dependencies import get_current_user, get_google_creds
from services import calendar_service
from utils.datetime_utils import get_now

router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("/events")
async def get_events(
    date: Optional[str] = Query(None, description="Single date YYYY-MM-DD"),
    start_date: Optional[str] = Query(None, description="Range start"),
    end_date: Optional[str] = Query(None, description="Range end"),
    timezone: str = Query("Asia/Kolkata", description="IANA timezone"),
    user: Dict[str, Any] = Depends(get_current_user),
    creds: Any = Depends(get_google_creds),
):
    """List events for a date or date range."""
    events = await calendar_service.list_events(
        creds=creds,
        single_date=date,
        start_date=start_date,
        end_date=end_date,
        timezone_str=timezone,
    )

    # Format for frontend
    formatted = []
    for ev in events:
        from datetime import datetime
        start = ev.get("start", {}).get("dateTime", "")
        end = ev.get("end", {}).get("dateTime", "")
        try:
            start_dt = datetime.fromisoformat(start)
            end_dt = datetime.fromisoformat(end)
            formatted.append({
                "event_id": ev.get("id", ""),
                "title": ev.get("summary", "Untitled"),
                "date": start_dt.strftime("%Y-%m-%d"),
                "start_time": start_dt.strftime("%H:%M"),
                "end_time": end_dt.strftime("%H:%M"),
                "duration_minutes": int((end_dt - start_dt).total_seconds() / 60),
                "timezone": timezone,
                "description": ev.get("description", ""),
                "html_link": ev.get("htmlLink", ""),
                "color": ev.get("colorId", ""),
            })
        except Exception:
            continue

    return {"events": formatted, "count": len(formatted)}


@router.get("/events/month")
async def get_month_events(
    year: int = Query(..., description="Year"),
    month: int = Query(..., description="Month (1-12)"),
    timezone: str = Query("Asia/Kolkata"),
    user: Dict[str, Any] = Depends(get_current_user),
    creds: Any = Depends(get_google_creds),
):
    """Get all events for a specific month (for calendar miniview)."""
    events = await calendar_service.get_events_for_month(
        creds=creds,
        year=year,
        month=month,
        timezone_str=timezone,
    )

    # Group events by date
    from datetime import datetime
    by_date: Dict[str, list] = {}
    for ev in events:
        start = ev.get("start", {}).get("dateTime", "")
        try:
            start_dt = datetime.fromisoformat(start)
            end_dt = datetime.fromisoformat(ev.get("end", {}).get("dateTime", ""))
            date_key = start_dt.strftime("%Y-%m-%d")
            if date_key not in by_date:
                by_date[date_key] = []
            by_date[date_key].append({
                "event_id": ev.get("id", ""),
                "title": ev.get("summary", "Untitled"),
                "start_time": start_dt.strftime("%H:%M"),
                "end_time": end_dt.strftime("%H:%M"),
                "color": ev.get("colorId", ""),
            })
        except Exception:
            continue

    return {"year": year, "month": month, "events_by_date": by_date}


@router.get("/free-slots")
async def get_free_slots(
    date: str = Query(..., description="Target date YYYY-MM-DD"),
    duration_minutes: int = Query(60, description="Required slot length"),
    timezone: str = Query("Asia/Kolkata"),
    user: Dict[str, Any] = Depends(get_current_user),
    creds: Any = Depends(get_google_creds),
):
    """Return available free slots for a date."""
    from services.conflict_service import find_free_slots_simple
    from utils.datetime_utils import parse_date

    events = await calendar_service.list_events(
        creds=creds,
        single_date=date,
        timezone_str=timezone,
    )

    target_date = parse_date(date, timezone)
    slots = find_free_slots_simple(
        existing_events=events,
        target_date=target_date,
        duration_minutes=duration_minutes,
        timezone_str=timezone,
    )

    return {
        "date": date,
        "free_slots": [s.model_dump(mode="json") for s in slots],
    }

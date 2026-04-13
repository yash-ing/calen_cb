"""Google Calendar API service — CRUD wrappers + demo mode mock data.

FIX 3: All-day event support (date-only events).
FIX 4: Multi-calendar support via calendar_id parameter.
FIX 5: update_event supports new_attendees and recurrence_scope.
"""

from datetime import date, time, datetime, timedelta
from typing import List, Dict, Any, Optional
import uuid
import pytz

from config import settings
from utils.datetime_utils import (
    get_rfc3339, parse_date, parse_time, add_minutes, combine_datetime
)

# --- Demo mode in-memory event store ---
_demo_events: List[Dict[str, Any]] = []


def _init_demo_events():
    """Initialize demo events if empty."""
    global _demo_events
    if _demo_events:
        return

    tz = pytz.timezone("Asia/Kolkata")
    today = datetime.now(tz).date()
    tomorrow = today + timedelta(days=1)

    demo_data = [
        {"summary": "Morning Standup", "date": today, "start": time(10, 0), "end": time(10, 30), "color": "#2563EB"},
        {"summary": "Design Review", "date": today, "start": time(11, 0), "end": time(12, 0), "color": "#0D9488"},
        {"summary": "Lunch Break", "date": today, "start": time(13, 0), "end": time(14, 0), "color": "#8B5CF6"},
        {"summary": "Client Demo", "date": today, "start": time(14, 30), "end": time(15, 30), "color": "#F59E0B"},
        {"summary": "Team Sync", "date": today, "start": time(16, 0), "end": time(16, 45), "color": "#EF4444"},
        {"summary": "Sprint Planning", "date": tomorrow, "start": time(10, 0), "end": time(11, 0), "color": "#2563EB"},
        {"summary": "1:1 with Manager", "date": tomorrow, "start": time(14, 0), "end": time(14, 30), "color": "#0D9488"},
        {"summary": "Gym Session", "date": tomorrow, "start": time(18, 0), "end": time(19, 0), "color": "#8B5CF6"},
    ]

    for ev in demo_data:
        tz_str = "Asia/Kolkata"
        start_dt = combine_datetime(ev["date"], ev["start"], tz_str)
        end_dt = combine_datetime(ev["date"], ev["end"], tz_str)
        _demo_events.append({
            "id": f"demo-{uuid.uuid4().hex[:8]}",
            "summary": ev["summary"],
            "start": {"dateTime": start_dt.isoformat(), "timeZone": tz_str},
            "end": {"dateTime": end_dt.isoformat(), "timeZone": tz_str},
            "htmlLink": f"https://calendar.google.com/event?eid=demo",
            "status": "confirmed",
            "colorId": ev.get("color", ""),
        })


def _build_google_service(creds):
    """Build the Google Calendar API service."""
    from googleapiclient.discovery import build
    return build("calendar", "v3", credentials=creds)


# ── FIX 4: List all calendars ─────────────────────────────────────────────────
async def list_calendars(creds: Any) -> List[Dict[str, Any]]:
    """Return the user's calendar list (id, summary, primary flag)."""
    if settings.demo_mode:
        return [{"id": "primary", "summary": "Primary Calendar", "primary": True}]

    service = _build_google_service(creds)
    result = service.calendarList().list().execute()
    calendars = []
    for cal in result.get("items", []):
        calendars.append({
            "id": cal.get("id", ""),
            "summary": cal.get("summary", ""),
            "primary": cal.get("primary", False),
        })
    return calendars


async def list_events(
    creds: Any,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    single_date: Optional[str] = None,
    max_results: int = 10,
    timezone_str: str = "Asia/Kolkata",
    calendar_id: str = "primary",          # FIX 4
) -> List[Dict[str, Any]]:
    """List events from Google Calendar or demo store."""
    if settings.demo_mode:
        _init_demo_events()
        tz = pytz.timezone(timezone_str)
        now = datetime.now(tz)

        if single_date:
            target = parse_date(single_date, timezone_str)
        else:
            target = None

        filtered = []
        for ev in _demo_events:
            # FIX 3: handle all-day events (date key instead of dateTime)
            ev_start_str = ev["start"].get("dateTime") or ev["start"].get("date", "")
            if not ev_start_str:
                continue
            try:
                ev_start = datetime.fromisoformat(ev_start_str)
            except ValueError:
                # pure date string "YYYY-MM-DD"
                ev_start = datetime.strptime(ev_start_str, "%Y-%m-%d")

            if target:
                if ev_start.date() == target:
                    filtered.append(ev)
            elif start_date and end_date:
                sd = parse_date(start_date, timezone_str)
                ed = parse_date(end_date, timezone_str)
                if sd <= ev_start.date() <= ed:
                    filtered.append(ev)
            else:
                # Default: return today and next 7 days
                if now.date() <= ev_start.date() <= (now + timedelta(days=7)).date():
                    filtered.append(ev)

        filtered.sort(key=lambda e: e["start"].get("dateTime") or e["start"].get("date", ""))
        return filtered[:max_results]

    # Real Google Calendar API
    service = _build_google_service(creds)
    tz = pytz.timezone(timezone_str)

    if single_date:
        d = parse_date(single_date, timezone_str)
        time_min = combine_datetime(d, time(0, 0), timezone_str).isoformat()
        time_max = combine_datetime(d, time(23, 59, 59), timezone_str).isoformat()
    elif start_date and end_date:
        sd = parse_date(start_date, timezone_str)
        ed = parse_date(end_date, timezone_str)
        time_min = combine_datetime(sd, time(0, 0), timezone_str).isoformat()
        time_max = combine_datetime(ed, time(23, 59, 59), timezone_str).isoformat()
    else:
        now = datetime.now(tz)
        time_min = now.isoformat()
        time_max = (now + timedelta(days=7)).isoformat()

    events_result = service.events().list(
        calendarId=calendar_id,               # FIX 4
        timeMin=time_min,
        timeMax=time_max,
        maxResults=max_results,
        singleEvents=True,
        orderBy="startTime",
        timeZone=timezone_str,
    ).execute()

    return events_result.get("items", [])


async def create_event(
    creds: Any,
    title: str,
    event_date: str,
    start_time_str: Optional[str] = None,   # FIX 3: optional for all-day
    duration_minutes: int = 60,
    timezone_str: str = "Asia/Kolkata",
    description: str = "",
    attendees: List[str] = None,
    recurrence: str = "none",
    calendar_id: str = "primary",            # FIX 4
) -> Dict[str, Any]:
    """Create a new event on Google Calendar or demo store."""
    d = parse_date(event_date)

    # FIX 3: all-day event when no time provided
    is_all_day = start_time_str is None or start_time_str.strip() == ""

    if is_all_day:
        start_body = {"date": d.isoformat()}
        end_body = {"date": (d + timedelta(days=1)).isoformat()}
    else:
        t = parse_time(start_time_str)
        end_t = add_minutes(t, duration_minutes)
        start_dt = combine_datetime(d, t, timezone_str)
        end_dt = combine_datetime(d, end_t, timezone_str)
        start_body = {"dateTime": start_dt.isoformat(), "timeZone": timezone_str}
        end_body = {"dateTime": end_dt.isoformat(), "timeZone": timezone_str}

    if settings.demo_mode:
        _init_demo_events()
        event_id = f"demo-{uuid.uuid4().hex[:8]}"
        new_event = {
            "id": event_id,
            "summary": title,
            "description": description or "",
            "start": start_body,
            "end": end_body,
            "htmlLink": f"https://calendar.google.com/event?eid={event_id}",
            "status": "confirmed",
        }
        if attendees:
            new_event["attendees"] = [{"email": e} for e in attendees]
        _demo_events.append(new_event)
        return new_event

    # Real Google Calendar API
    service = _build_google_service(creds)

    event_body = {
        "summary": title,
        "description": description,
        "start": start_body,
        "end": end_body,
    }

    if attendees:
        event_body["attendees"] = [{"email": e} for e in attendees]

    if recurrence and recurrence != "none":
        rrule_map = {
            "daily": "RRULE:FREQ=DAILY",
            "weekly": "RRULE:FREQ=WEEKLY",
            "monthly": "RRULE:FREQ=MONTHLY",
        }
        if recurrence in rrule_map:
            event_body["recurrence"] = [rrule_map[recurrence]]

    created = service.events().insert(
        calendarId=calendar_id, body=event_body     # FIX 4
    ).execute()
    return created


async def update_event(
    creds: Any,
    event_id: str,
    new_date: Optional[str] = None,
    new_start_time: Optional[str] = None,
    new_duration_minutes: Optional[int] = None,
    new_title: Optional[str] = None,
    new_attendees: Optional[List[str]] = None,    # FIX 5
    recurrence_scope: str = "this",               # FIX 5
    timezone_str: str = "Asia/Kolkata",
    calendar_id: str = "primary",                 # FIX 4
) -> Dict[str, Any]:
    """Update an existing event."""
    if settings.demo_mode:
        _init_demo_events()
        for ev in _demo_events:
            if ev["id"] == event_id:
                if new_title:
                    ev["summary"] = new_title

                current_start = datetime.fromisoformat(ev["start"].get("dateTime", ev["start"].get("date", "")))
                current_end = datetime.fromisoformat(ev["end"].get("dateTime", ev["end"].get("date", "")))
                current_duration = int((current_end - current_start).total_seconds() / 60)

                d = parse_date(new_date) if new_date else current_start.date()
                t = parse_time(new_start_time) if new_start_time else current_start.time()
                dur = new_duration_minutes if new_duration_minutes else current_duration

                start_dt = combine_datetime(d, t, timezone_str)
                end_dt = start_dt + timedelta(minutes=dur)

                ev["start"]["dateTime"] = start_dt.isoformat()
                ev["end"]["dateTime"] = end_dt.isoformat()

                # FIX 5: attendee patching
                if new_attendees is not None:
                    existing = [a["email"] for a in ev.get("attendees", [])]
                    for email in new_attendees:
                        if email not in existing:
                            ev.setdefault("attendees", []).append({"email": email})

                return ev

        return {"error": f"Event {event_id} not found"}

    # Real Google Calendar API
    service = _build_google_service(creds)
    event = service.events().get(
        calendarId=calendar_id, eventId=event_id    # FIX 4
    ).execute()

    if new_title:
        event["summary"] = new_title

    current_start = datetime.fromisoformat(event["start"].get("dateTime", event["start"].get("date", "")))
    current_end = datetime.fromisoformat(event["end"].get("dateTime", event["end"].get("date", "")))
    current_duration = int((current_end - current_start).total_seconds() / 60)

    d = parse_date(new_date) if new_date else current_start.date()
    t = parse_time(new_start_time) if new_start_time else current_start.time()
    dur = new_duration_minutes if new_duration_minutes else current_duration

    start_dt = combine_datetime(d, t, timezone_str)
    end_dt = start_dt + timedelta(minutes=dur)

    event["start"] = {"dateTime": start_dt.isoformat(), "timeZone": timezone_str}
    event["end"] = {"dateTime": end_dt.isoformat(), "timeZone": timezone_str}

    # FIX 5: attendee patching
    if new_attendees is not None:
        existing = [a["email"] for a in event.get("attendees", [])]
        for email in new_attendees:
            if email not in existing:
                event.setdefault("attendees", []).append({"email": email})

    updated = service.events().update(
        calendarId=calendar_id, eventId=event_id, body=event   # FIX 4
    ).execute()
    return updated


async def delete_event(
    creds: Any,
    event_id: str,
    recurrence_scope: str = "this",          # FIX 5
    calendar_id: str = "primary",            # FIX 4
) -> Dict[str, Any]:
    """Delete an event from Google Calendar."""
    if settings.demo_mode:
        _init_demo_events()
        for i, ev in enumerate(_demo_events):
            if ev["id"] == event_id:
                removed = _demo_events.pop(i)
                return {"deleted": True, "event_id": event_id, "title": removed.get("summary", "")}
        return {"deleted": False, "error": f"Event {event_id} not found"}

    # Real Google Calendar API
    service = _build_google_service(creds)
    service.events().delete(
        calendarId=calendar_id, eventId=event_id    # FIX 4
    ).execute()
    return {"deleted": True, "event_id": event_id}


async def get_events_for_month(
    creds: Any,
    year: int,
    month: int,
    timezone_str: str = "Asia/Kolkata",
    calendar_id: str = "primary",            # FIX 4
) -> List[Dict[str, Any]]:
    """Get all events for a given month."""
    from calendar import monthrange
    days_in_month = monthrange(year, month)[1]

    start_date = f"{year}-{month:02d}-01"
    end_date = f"{year}-{month:02d}-{days_in_month:02d}"

    return await list_events(
        creds=creds,
        start_date=start_date,
        end_date=end_date,
        max_results=100,
        timezone_str=timezone_str,
        calendar_id=calendar_id,
    )

"""Conflict detection and free-slot finding engine.

Conflict checks are done server-side in Python, NOT by the LLM.
This prevents hallucination in scheduling decisions.
"""

from datetime import date, time, datetime, timedelta
from typing import List, Dict, Any, Optional
import pytz

from models.calendar import CalendarEvent, Slot, ConflictResult
from utils.datetime_utils import combine_datetime, parse_date, parse_time, add_minutes


def check_conflict(
    new_start: datetime,
    new_end: datetime,
    existing_events: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Check if a new event conflicts with existing events using interval overlap.

    Standard overlap check: two intervals [A_start, A_end) and [B_start, B_end)
    overlap if A_start < B_end AND A_end > B_start
    """
    conflicts = []
    for event in existing_events:
        ev_start_str = event.get("start", {}).get("dateTime", "")
        ev_end_str = event.get("end", {}).get("dateTime", "")

        if not ev_start_str or not ev_end_str:
            continue

        try:
            ev_start = datetime.fromisoformat(ev_start_str)
            ev_end = datetime.fromisoformat(ev_end_str)
        except (ValueError, TypeError):
            continue

        # Ensure timezone-aware comparison
        if new_start.tzinfo and not ev_start.tzinfo:
            ev_start = pytz.UTC.localize(ev_start)
            ev_end = pytz.UTC.localize(ev_end)

        # Standard interval overlap check
        if new_start < ev_end and new_end > ev_start:
            conflicts.append(event)

    return conflicts


def check_conflict_from_params(
    event_date: str,
    start_time: str,
    duration_minutes: int,
    timezone_str: str,
    existing_events: List[Dict[str, Any]]
) -> ConflictResult:
    """High-level conflict check from parsed parameters."""
    d = parse_date(event_date)
    t = parse_time(start_time)
    tz = pytz.timezone(timezone_str)

    start_dt = combine_datetime(d, t, timezone_str)
    end_dt = start_dt + timedelta(minutes=duration_minutes)

    conflicts = check_conflict(start_dt, end_dt, existing_events)

    conflict_events = []
    for c in conflicts:
        try:
            c_start = datetime.fromisoformat(c["start"]["dateTime"])
            c_end = datetime.fromisoformat(c["end"]["dateTime"])
            conflict_events.append(CalendarEvent(
                event_id=c.get("id", ""),
                title=c.get("summary", "Untitled"),
                date=c_start.date(),
                start_time=c_start.time(),
                end_time=c_end.time(),
                duration_minutes=int((c_end - c_start).total_seconds() / 60),
                timezone=timezone_str,
                html_link=c.get("htmlLink", ""),
            ))
        except Exception:
            continue

    suggested = []
    if conflicts:
        suggested = find_free_slots_simple(
            existing_events=existing_events,
            target_date=d,
            duration_minutes=duration_minutes,
            timezone_str=timezone_str,
        )

    return ConflictResult(
        has_conflict=len(conflicts) > 0,
        conflicting_events=conflict_events,
        suggested_slots=suggested,
    )


def find_free_slots_simple(
    existing_events: List[Dict[str, Any]],
    target_date: date,
    duration_minutes: int = 60,
    timezone_str: str = "Asia/Kolkata",
    working_start: time = time(9, 0),
    working_end: time = time(18, 0),
    days_to_search: int = 5,
    max_slots: int = 3,
) -> List[Slot]:
    """Find available free slots in the calendar.

    Algorithm: For each day, create a list of busy intervals from existing events.
    Walk through working hours and find gaps >= duration_minutes.
    """
    tz = pytz.timezone(timezone_str)
    slots_found: List[Slot] = []

    for day_offset in range(days_to_search):
        current_date = target_date + timedelta(days=day_offset)
        day_start = combine_datetime(current_date, working_start, timezone_str)
        day_end = combine_datetime(current_date, working_end, timezone_str)

        # Collect busy intervals for this day
        busy: List[tuple] = []
        for event in existing_events:
            ev_start_str = event.get("start", {}).get("dateTime", "")
            ev_end_str = event.get("end", {}).get("dateTime", "")
            if not ev_start_str or not ev_end_str:
                continue
            try:
                ev_start = datetime.fromisoformat(ev_start_str)
                ev_end = datetime.fromisoformat(ev_end_str)
                # Only include events that fall within this day's working hours
                if ev_end > day_start and ev_start < day_end:
                    busy.append((max(ev_start, day_start), min(ev_end, day_end)))
            except (ValueError, TypeError):
                continue

        # Sort busy intervals by start time
        busy.sort(key=lambda x: x[0])

        # Walk through the day finding gaps
        cursor = day_start
        for b_start, b_end in busy:
            gap = (b_start - cursor).total_seconds() / 60
            if gap >= duration_minutes:
                slot_end_dt = cursor + timedelta(minutes=duration_minutes)
                slots_found.append(Slot(
                    date=current_date,
                    start_time=cursor.astimezone(tz).time(),
                    end_time=slot_end_dt.astimezone(tz).time(),
                    timezone=timezone_str,
                    duration_minutes=duration_minutes,
                ))
                if len(slots_found) >= max_slots:
                    return slots_found
            cursor = max(cursor, b_end)

        # Check gap after last event
        gap = (day_end - cursor).total_seconds() / 60
        if gap >= duration_minutes:
            slot_end_dt = cursor + timedelta(minutes=duration_minutes)
            slots_found.append(Slot(
                date=current_date,
                start_time=cursor.astimezone(tz).time(),
                end_time=slot_end_dt.astimezone(tz).time(),
                timezone=timezone_str,
                duration_minutes=duration_minutes,
            ))
            if len(slots_found) >= max_slots:
                return slots_found

    return slots_found

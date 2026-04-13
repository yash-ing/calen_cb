"""Datetime utility functions for timezone conversion and natural language date parsing."""

from datetime import datetime, date, time, timedelta
from dateutil import parser as dateutil_parser
import pytz
from typing import Optional


def get_now(timezone: str = "Asia/Kolkata") -> datetime:
    """Get current datetime in the given timezone."""
    tz = pytz.timezone(timezone)
    return datetime.now(tz)


def parse_date(date_str: str, timezone: str = "Asia/Kolkata") -> date:
    """Parse a date string (YYYY-MM-DD) to a date object."""
    try:
        return dateutil_parser.parse(date_str).date()
    except (ValueError, TypeError):
        return get_now(timezone).date()


def parse_time(time_str: str) -> time:
    """Parse a time string (HH:MM) to a time object."""
    try:
        return dateutil_parser.parse(time_str).time()
    except (ValueError, TypeError):
        return time(9, 0)


def combine_datetime(d: date, t: time, timezone: str = "Asia/Kolkata") -> datetime:
    """Combine date and time into a timezone-aware datetime."""
    tz = pytz.timezone(timezone)
    naive = datetime.combine(d, t)
    return tz.localize(naive)


def to_utc(dt: datetime) -> datetime:
    """Convert a datetime to UTC."""
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)
    return dt.astimezone(pytz.UTC)


def to_local(dt: datetime, timezone: str = "Asia/Kolkata") -> datetime:
    """Convert a datetime to a local timezone."""
    tz = pytz.timezone(timezone)
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)
    return dt.astimezone(tz)


def format_time_12h(t: time) -> str:
    """Format a time object to 12-hour format."""
    return datetime.combine(date.today(), t).strftime("%-I:%M %p").replace("-", "")


def format_datetime_display(dt: datetime, timezone: str = "Asia/Kolkata") -> str:
    """Format a datetime for display in a user-friendly way."""
    local_dt = to_local(dt, timezone)
    return local_dt.strftime("%B %d, %Y at %I:%M %p %Z")


def get_rfc3339(d: date, t: time, timezone: str = "Asia/Kolkata") -> str:
    """Get an RFC3339 formatted datetime string for Google Calendar API."""
    dt = combine_datetime(d, t, timezone)
    return dt.isoformat()


def add_minutes(t: time, minutes: int) -> time:
    """Add minutes to a time object, returning a new time."""
    dt = datetime.combine(date.today(), t) + timedelta(minutes=minutes)
    return dt.time()

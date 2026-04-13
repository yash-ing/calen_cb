"""Pydantic models for calendar events, slots, and conflicts."""

from pydantic import BaseModel, Field
from datetime import date, time
from typing import Optional, List


class CalendarEvent(BaseModel):
    event_id: str = ""
    title: str
    date: date
    start_time: time
    end_time: time
    duration_minutes: int = 60
    timezone: str = "Asia/Kolkata"
    description: Optional[str] = None
    attendees: List[str] = Field(default_factory=list)
    html_link: Optional[str] = None
    is_all_day: bool = False
    recurrence: str = "none"
    color: Optional[str] = None


class Slot(BaseModel):
    date: date
    start_time: time
    end_time: time
    timezone: str
    duration_minutes: int


class ConflictResult(BaseModel):
    has_conflict: bool
    conflicting_events: List[CalendarEvent] = Field(default_factory=list)
    suggested_slots: List[Slot] = Field(default_factory=list)

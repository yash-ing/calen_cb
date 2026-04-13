"""Pydantic models for chat requests, responses, and tool call records."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from models.calendar import CalendarEvent, Slot


class ChatRequest(BaseModel):
    session_id: str
    message: str
    timezone: str = "Asia/Kolkata"
    context_window: int = 20


class ToolCallRecord(BaseModel):
    function_name: str
    arguments: Dict[str, Any]
    result: Dict[str, Any]
    duration_ms: int = 0


class ChatResponse(BaseModel):
    response: str
    session_id: str
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    events_affected: List[CalendarEvent] = Field(default_factory=list)
    suggested_slots: Optional[List[Slot]] = None
    any_tool_used: bool = False  # FIX 7
    error: Optional[str] = None


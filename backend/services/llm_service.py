"""LLM Service — Groq (OpenAI-compatible) client with function calling orchestration.

FIX 4: Multi-calendar support — passes calendar_id through to all calendar calls.
FIX 5: Passes new_attendees + recurrence_scope to update_event / delete_event.
FIX 6: Passes start_hour / end_hour to find_free_slot.
"""

import json
import time as time_module
from datetime import datetime, date, time
from typing import List, Dict, Any, Optional

from openai import AsyncOpenAI
from config import settings
from function_definitions.calendar_functions import CALENDAR_FUNCTIONS
from services import calendar_service, conflict_service
from services.conflict_service import check_conflict_from_params, find_free_slots_simple
from utils.datetime_utils import get_now, parse_date, parse_time

# Always build from current settings (not module-level cached) so that
# changes to GROQ_API_KEY / LLM_MODEL survive uvicorn --reload.
def _get_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=settings.groq_api_key,
        base_url=settings.llm_base_url,
    )


def build_system_prompt(timezone: str = "Asia/Kolkata", user_name: str = "User") -> str:
    """Build the system prompt with current context injected."""
    now = get_now(timezone)
    return f"""You are CalendarAI, a professional and efficient AI scheduling assistant. You help users manage their Google Calendar through natural conversation.

CONTEXT:
- Today's date: {now.strftime('%Y-%m-%d')} ({now.strftime('%A')})
- Current time: {now.strftime('%H:%M %Z')}
- User timezone: {timezone}
- User name: {user_name}

BEHAVIOUR RULES:
1. ALWAYS call check_conflicts before creating any event.
2. If a conflict exists, DO NOT create the event. Instead, present the conflict and suggest 3 free alternatives.
3. ALWAYS call list_events before update_event or delete_event to get event_id.
4. Before deleting any event, ask for confirmation unless confirmed=True.
5. For vague times ('morning', 'afternoon'), pick a reasonable default and mention it in your response so the user can correct you.
6. For recurring events, always confirm the recurrence pattern.
7. Never guess an event_id. Always retrieve it from list_events first.
8. If the user mentions a specific calendar (e.g. "work calendar"), call list_calendars first to resolve the calendar_id.
9. For all-day events (no specific time), omit the start_time parameter in create_event.

RESPONSE FORMAT:
- Be concise. 1-3 sentences for confirmations.
- For listing events, use a clean markdown table or bulleted list.
- For free slots, list as: '- 10:00 AM - 11:00 AM (Monday Jan 13)'
- Always mention the timezone when confirming a scheduled time.
- Use the user's first name occasionally for warmth, not every message.

SCOPE LIMITS:
- Only answer calendar-related questions.
- If the user asks something unrelated, politely redirect to calendar tasks."""


async def call_llm(
    messages: List[Dict[str, Any]],
    tools: Optional[List[Dict]] = None,
    tool_choice: str = "auto",
) -> Any:
    """Call the Groq LLM (OpenAI-compatible) with optional function calling."""
    client = _get_client()

    kwargs = {
        "model": settings.llm_model,
        "messages": messages,
        "max_tokens": settings.llm_max_tokens,
        "temperature": 0.7,
    }

    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = tool_choice

    response = await client.chat.completions.create(**kwargs)
    return response


async def execute_calendar_function(
    fn_name: str,
    fn_args: Dict[str, Any],
    creds: Any,
    timezone_str: str = "Asia/Kolkata",
) -> Dict[str, Any]:
    """Execute a calendar function called by the LLM."""
    cal_id = fn_args.get("calendar_id", "primary")   # FIX 4

    try:
        if fn_name == "list_events":
            events = await calendar_service.list_events(
                creds=creds,
                single_date=fn_args.get("date"),
                start_date=fn_args.get("start_date"),
                end_date=fn_args.get("end_date"),
                max_results=fn_args.get("max_results", 10),
                timezone_str=timezone_str,
                calendar_id=cal_id,
            )
            # Format events for LLM readability
            formatted = []
            for ev in events:
                # FIX 3: handle all-day events
                start = ev.get("start", {}).get("dateTime") or ev.get("start", {}).get("date", "")
                end = ev.get("end", {}).get("dateTime") or ev.get("end", {}).get("date", "")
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
                        "is_all_day": "date" in ev.get("start", {}),
                    })
                except Exception:
                    # All-day events with date-only strings
                    formatted.append({
                        "event_id": ev.get("id", ""),
                        "title": ev.get("summary", "Untitled"),
                        "date": start,
                        "is_all_day": True,
                    })
            return {"events": formatted, "count": len(formatted)}

        elif fn_name == "check_conflicts":
            events = await calendar_service.list_events(
                creds=creds,
                single_date=fn_args["date"],
                timezone_str=fn_args.get("timezone", timezone_str),
                calendar_id=cal_id,
            )
            result = check_conflict_from_params(
                event_date=fn_args["date"],
                start_time=fn_args["start_time"],
                duration_minutes=fn_args.get("duration_minutes", 60),
                timezone_str=fn_args.get("timezone", timezone_str),
                existing_events=events,
            )
            return result.model_dump(mode="json")

        elif fn_name == "create_event":
            event = await calendar_service.create_event(
                creds=creds,
                title=fn_args["title"],
                event_date=fn_args["date"],
                start_time_str=fn_args.get("start_time"),   # FIX 3: optional
                duration_minutes=fn_args.get("duration_minutes", 60),
                timezone_str=fn_args.get("timezone", timezone_str),
                description=fn_args.get("description", ""),
                attendees=fn_args.get("attendees"),
                recurrence=fn_args.get("recurrence", "none"),
                calendar_id=cal_id,
            )
            return {
                "created": True,
                "event_id": event.get("id", ""),
                "title": event.get("summary", ""),
                "htmlLink": event.get("htmlLink", ""),
            }

        elif fn_name == "update_event":
            result = await calendar_service.update_event(
                creds=creds,
                event_id=fn_args["event_id"],
                new_date=fn_args.get("new_date"),
                new_start_time=fn_args.get("new_start_time"),
                new_duration_minutes=fn_args.get("new_duration_minutes"),
                new_title=fn_args.get("new_title"),
                new_attendees=fn_args.get("new_attendees"),            # FIX 5
                recurrence_scope=fn_args.get("recurrence_scope", "this"),  # FIX 5
                timezone_str=timezone_str,
                calendar_id=cal_id,
            )
            return {
                "updated": True,
                "event_id": fn_args["event_id"],
                "changes": {k: v for k, v in fn_args.items() if k != "event_id"},
            }

        elif fn_name == "delete_event":
            if not fn_args.get("confirmed", False):
                return {
                    "deleted": False,
                    "message": "Please confirm deletion. Ask the user if they are sure.",
                }
            result = await calendar_service.delete_event(
                creds=creds,
                event_id=fn_args["event_id"],
                recurrence_scope=fn_args.get("recurrence_scope", "this"),  # FIX 5
                calendar_id=cal_id,
            )
            return result

        elif fn_name == "find_free_slot":
            target_date = parse_date(
                fn_args.get("date", get_now(timezone_str).strftime("%Y-%m-%d")),
                timezone_str
            )
            days = fn_args.get("days_to_search", 5)
            events = await calendar_service.list_events(
                creds=creds,
                start_date=target_date.strftime("%Y-%m-%d"),
                end_date=(target_date + __import__('datetime').timedelta(days=days)).strftime("%Y-%m-%d"),
                max_results=50,
                timezone_str=timezone_str,
                calendar_id=cal_id,
            )

            # FIX 6: configurable working hours via start_hour/end_hour
            start_hour = fn_args.get("start_hour")
            end_hour = fn_args.get("end_hour")
            if start_hour is not None:
                working_start = time(int(start_hour), 0)
            else:
                working_start = parse_time(fn_args.get("working_hours_start", "09:00"))
            if end_hour is not None:
                working_end = time(int(end_hour), 0)
            else:
                working_end = parse_time(fn_args.get("working_hours_end", "18:00"))

            slots = find_free_slots_simple(
                existing_events=events,
                target_date=target_date,
                duration_minutes=fn_args.get("duration_minutes", 60),
                timezone_str=timezone_str,
                working_start=working_start,
                working_end=working_end,
                days_to_search=days,
            )
            return {
                "free_slots": [s.model_dump(mode="json") for s in slots],
                "count": len(slots),
            }

        # FIX 4: list_calendars tool
        elif fn_name == "list_calendars":
            calendars = await calendar_service.list_calendars(creds=creds)
            return {"calendars": calendars, "count": len(calendars)}

        else:
            return {"error": f"Unknown function: {fn_name}"}

    except Exception as e:
        return {"error": str(e)}

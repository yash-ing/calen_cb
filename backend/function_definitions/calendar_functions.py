"""OpenAI function schemas for the calendar operations.

These exact JSON schemas are passed to the LLM in the `tools` parameter.
The LLM reads these descriptions to decide which function to call.

FIX 4: added calendar_id to all tools.
FIX 5: added new_attendees + recurrence_scope to update_event / delete_event.
FIX 6: added start_hour / end_hour to find_free_slot.
"""

CALENDAR_FUNCTIONS = [
    {
        "type": "function",
        "function": {
            "name": "create_event",
            "description": (
                "Creates a new event on the user's Google Calendar. "
                "Use when the user wants to schedule, book, add, or set "
                "a meeting, reminder, or appointment. "
                "Always check for conflicts first using check_conflicts."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Event title/name"
                    },
                    "date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Start time in HH:MM 24-hour format. Omit for all-day events."
                    },
                    "duration_minutes": {
                        "type": "integer",
                        "description": "Duration in minutes, default 60"
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional event body/notes"
                    },
                    "attendees": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of attendee email addresses"
                    },
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone, e.g. Asia/Kolkata"
                    },
                    "recurrence": {
                        "type": "string",
                        "enum": ["none", "daily", "weekly", "monthly"],
                        "description": "Recurrence rule, default none"
                    },
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID, default 'primary'. Use list_calendars to discover IDs."
                    },
                },
                "required": ["title", "date", "timezone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_events",
            "description": (
                "Lists events on the user's calendar for a given date or date range. "
                "Use when user asks: what is on my calendar, what do I have today, "
                "show my schedule, what meetings do I have."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Single date YYYY-MM-DD"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Range start if multi-day query YYYY-MM-DD"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Range end if multi-day query YYYY-MM-DD"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Max events to return, default 10"
                    },
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID, default 'primary'"
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_conflicts",
            "description": (
                "Checks whether a proposed time slot conflicts with existing calendar events. "
                "ALWAYS call this before create_event. Returns list of conflicting events, "
                "empty list if slot is free."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Date YYYY-MM-DD"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Proposed start time HH:MM"
                    },
                    "duration_minutes": {
                        "type": "integer",
                        "description": "Proposed duration in minutes"
                    },
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone"
                    },
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID, default 'primary'"
                    },
                },
                "required": ["date", "start_time", "duration_minutes", "timezone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_free_slot",
            "description": (
                "Finds the next available free time slots in the user's calendar. "
                "Use when user asks: find a free slot, when am I free, suggest a time. "
                "Returns top 3 available slots."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Preferred date YYYY-MM-DD"
                    },
                    "duration_minutes": {
                        "type": "integer",
                        "description": "Required slot length in minutes, default 60"
                    },
                    "working_hours_start": {
                        "type": "string",
                        "description": "Working hours start, default 09:00"
                    },
                    "working_hours_end": {
                        "type": "string",
                        "description": "Working hours end, default 18:00"
                    },
                    "start_hour": {
                        "type": "integer",
                        "description": "Working day start hour (0-23), default 9. Overrides working_hours_start."
                    },
                    "end_hour": {
                        "type": "integer",
                        "description": "Working day end hour (0-23), default 18. Overrides working_hours_end."
                    },
                    "days_to_search": {
                        "type": "integer",
                        "description": "How many days ahead to search, default 5"
                    },
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID, default 'primary'"
                    },
                },
                "required": ["duration_minutes"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_event",
            "description": (
                "Updates an existing calendar event — change time, title, duration, or attendees. "
                "Use when user says: move, reschedule, change, update, edit. "
                "Requires event_id from a prior list_events call."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {
                        "type": "string",
                        "description": "Google Calendar event ID"
                    },
                    "new_date": {
                        "type": "string",
                        "description": "New date YYYY-MM-DD"
                    },
                    "new_start_time": {
                        "type": "string",
                        "description": "New start time HH:MM"
                    },
                    "new_duration_minutes": {
                        "type": "integer",
                        "description": "New duration in minutes"
                    },
                    "new_title": {
                        "type": "string",
                        "description": "New event title"
                    },
                    "new_attendees": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Email addresses of attendees to add"
                    },
                    "recurrence_scope": {
                        "type": "string",
                        "enum": ["this", "thisAndFollowing", "all"],
                        "description": "For recurring events: edit this instance, this and future, or all. Default 'this'."
                    },
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID, default 'primary'"
                    },
                },
                "required": ["event_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_event",
            "description": (
                "Deletes a calendar event. Use when user says cancel, remove, delete. "
                "Always confirm with user before deleting by asking in your response. "
                "Requires event_id."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {
                        "type": "string",
                        "description": "Google Calendar event ID"
                    },
                    "confirmed": {
                        "type": "boolean",
                        "description": "True if user already confirmed deletion"
                    },
                    "recurrence_scope": {
                        "type": "string",
                        "enum": ["this", "thisAndFollowing", "all"],
                        "description": "For recurring events: delete this instance, this and future, or all. Default 'this'."
                    },
                    "calendar_id": {
                        "type": "string",
                        "description": "Calendar ID, default 'primary'"
                    },
                },
                "required": ["event_id", "confirmed"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_calendars",
            "description": (
                "Lists all calendars the user has access to. "
                "Returns calendar IDs and names. Use when user mentions "
                "a specific calendar like 'work calendar' or 'personal calendar'."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]

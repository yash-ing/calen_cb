"""Chat router — Main chat endpoint with LLM orchestration."""

import json
import uuid
import time as time_module
from typing import Dict, Any, List

from fastapi import APIRouter, Depends, HTTPException

from config import settings
from dependencies import get_current_user, get_google_creds
from models.chat import ChatRequest, ChatResponse, ToolCallRecord
from models.calendar import CalendarEvent
from services import session_service
from services.llm_service import call_llm, build_system_prompt, execute_calendar_function
from function_definitions.calendar_functions import CALENDAR_FUNCTIONS
from utils.datetime_utils import get_now

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("")
async def chat(
    req: ChatRequest,
    user: Dict[str, Any] = Depends(get_current_user),
    creds: Any = Depends(get_google_creds),
):
    """Main chat endpoint — orchestrates LLM + calendar actions.

    Flow:
    1. Load conversation history
    2. Append user message
    3. Call LLM with function definitions
    4. If LLM returns tool_calls, execute them and loop
    5. Return final natural language response + metadata
    """
    try:
        # 1. Load or initialize history
        history = session_service.get_history(req.session_id, req.context_window)

        if not history:
            # Add system prompt for new conversations
            system_msg = {
                "role": "system",
                "content": build_system_prompt(
                    timezone=req.timezone,
                    user_name=user.get("name", "User"),
                ),
            }
            history = [system_msg]

        # 2. Append user message
        history.append({"role": "user", "content": req.message})

        tool_calls_made: List[ToolCallRecord] = []
        events_affected: List[CalendarEvent] = []
        any_tool_used = False  # FIX 7: track if ANY tool was called
        max_tool_rounds = 5  # Safety limit

        # 3. LLM call loop (handles multi-step tool calling)
        for _ in range(max_tool_rounds):
            response = await call_llm(
                messages=history,
                tools=CALENDAR_FUNCTIONS,
                tool_choice="auto",
            )

            choice = response.choices[0]

            # If LLM wants to call a tool
            if choice.finish_reason == "tool_calls" or (
                choice.message.tool_calls and len(choice.message.tool_calls) > 0
            ):
                # Append assistant message with tool calls
                assistant_msg = {
                    "role": "assistant",
                    "content": choice.message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in choice.message.tool_calls
                    ],
                }
                history.append(assistant_msg)

                # Execute each tool call
                for tc in choice.message.tool_calls:
                    fn_name = tc.function.name
                    fn_args = json.loads(tc.function.arguments)

                    start_time = time_module.time()
                    result = await execute_calendar_function(
                        fn_name=fn_name,
                        fn_args=fn_args,
                        creds=creds,
                        timezone_str=req.timezone,
                    )
                    duration_ms = int((time_module.time() - start_time) * 1000)
                    any_tool_used = True  # FIX 7

                    # Track tool call for UI
                    tool_calls_made.append(ToolCallRecord(
                        function_name=fn_name,
                        arguments=fn_args,
                        result=result,
                        duration_ms=duration_ms,
                    ))

                    # Track events affected
                    if fn_name == "create_event" and result.get("created"):
                        try:
                            from utils.datetime_utils import add_minutes, parse_time, parse_date
                            d = parse_date(fn_args["date"])
                            t = parse_time(fn_args.get("start_time", "09:00"))
                            dur = fn_args.get("duration_minutes", 60)
                            end_t = add_minutes(t, dur)
                            events_affected.append(CalendarEvent(
                                event_id=result.get("event_id", ""),
                                title=fn_args["title"],
                                date=d,
                                start_time=t,
                                end_time=end_t,
                                duration_minutes=dur,
                                timezone=fn_args.get("timezone", req.timezone),
                                html_link=result.get("htmlLink", ""),
                            ))
                        except Exception:
                            pass

                    # Append tool result to history
                    history.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(result, default=str),
                    })
            else:
                # LLM returned a direct response (no more tool calls)
                break

        # 4. Get final response content
        final_content = response.choices[0].message.content or ""

        # Append final assistant message
        history.append({"role": "assistant", "content": final_content})

        # 5. Save history
        session_service.save_history(req.session_id, history, user.get("user_id", ""))

        # 6. Build suggested_slots if conflict was detected
        suggested_slots = None
        for tc in tool_calls_made:
            if tc.function_name == "check_conflicts" and tc.result.get("has_conflict"):
                from models.calendar import Slot
                raw_slots = tc.result.get("suggested_slots", [])
                suggested_slots = []
                for s in raw_slots:
                    try:
                        suggested_slots.append(Slot(**s))
                    except Exception:
                        pass

        return ChatResponse(
            response=final_content,
            session_id=req.session_id,
            tool_calls=tool_calls_made,
            events_affected=events_affected,
            suggested_slots=suggested_slots,
            any_tool_used=any_tool_used,  # FIX 7
        )

    except Exception as e:
        import traceback
        import logging
        logging.getLogger(__name__).error(f"Chat error: {e}\n{traceback.format_exc()}")
        # Save history even on error
        if history:
            session_service.save_history(req.session_id, history, user.get("user_id", ""))
        return ChatResponse(
            response="I'm sorry, I encountered an error processing your request. Please try again.",
            session_id=req.session_id,
            error=str(e),
        )


@router.get("/history/{session_id}")
async def get_history(
    session_id: str,
    user: Dict[str, Any] = Depends(get_current_user),
):
    """Return full message history for a session."""
    history = session_service.get_history(session_id, context_window=100)
    # Filter out system messages for the client
    return {
        "session_id": session_id,
        "messages": [
            m for m in history
            if m.get("role") in ("user", "assistant")
        ],
    }


@router.delete("/history/{session_id}")
async def clear_history(
    session_id: str,
    user: Dict[str, Any] = Depends(get_current_user),
):
    """Clear conversation history for a session."""
    session_service.clear_history(session_id)
    return {"message": f"History cleared for session {session_id}"}


@router.get("/sessions")
async def list_sessions(user: Dict[str, Any] = Depends(get_current_user)):
    """List all chat sessions for the current user."""
    sessions = session_service.get_all_sessions(user.get("user_id", ""))
    return {"sessions": sessions}

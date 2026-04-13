"""SQLite-backed session and conversation history store (FIX 2).

Replaced the in-memory _sessions dict with a SQLite database at
backend/sessions.db so chat history survives server restarts.
All function signatures remain identical.
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

_DB_PATH = Path(__file__).parent.parent / "sessions.db"

# ── initialise DB on module load ──────────────────────────────────────────────
_conn = sqlite3.connect(str(_DB_PATH), check_same_thread=False)
_conn.execute("PRAGMA journal_mode=WAL")
_conn.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        session_id   TEXT PRIMARY KEY,
        user_id      TEXT NOT NULL DEFAULT '',
        history      TEXT NOT NULL DEFAULT '[]',
        last_active  TEXT NOT NULL DEFAULT ''
    )
""")
_conn.commit()


def get_history(session_id: str, context_window: int = 20) -> List[Dict[str, Any]]:
    """Get conversation history for a session, limited by context window."""
    row = _conn.execute(
        "SELECT history FROM sessions WHERE session_id = ?", (session_id,)
    ).fetchone()

    if row is None:
        return []

    messages: List[Dict[str, Any]] = json.loads(row[0])

    # Always keep the system message (first message) + last N messages
    if len(messages) <= context_window:
        return list(messages)

    system_msgs = [m for m in messages if m.get("role") == "system"]
    non_system = [m for m in messages if m.get("role") != "system"]
    return system_msgs + non_system[-(context_window - len(system_msgs)):]


def save_history(session_id: str, messages: List[Dict[str, Any]], user_id: str = ""):
    """Save full message history for a session (upsert)."""
    now = datetime.now(timezone.utc).isoformat()
    history_json = json.dumps(messages, default=str)
    _conn.execute(
        """
        INSERT INTO sessions (session_id, user_id, history, last_active)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(session_id) DO UPDATE SET
            history     = excluded.history,
            user_id     = excluded.user_id,
            last_active = excluded.last_active
        """,
        (session_id, user_id, history_json, now),
    )
    _conn.commit()


def append_message(session_id: str, message: Dict[str, Any]):
    """Append a single message to session history."""
    messages = get_history(session_id, context_window=10_000)  # load all
    messages.append(message)
    save_history(session_id, messages)


def clear_history(session_id: str):
    """Clear conversation history for a session."""
    _conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
    _conn.commit()


def get_all_sessions(user_id: str) -> List[Dict[str, Any]]:
    """Get all sessions for a user."""
    rows = _conn.execute(
        "SELECT session_id, history, last_active FROM sessions WHERE user_id = ?",
        (user_id,),
    ).fetchall()

    result = []
    for session_id, history_json, last_active in rows:
        messages = json.loads(history_json)
        # Get first user message as preview
        preview = ""
        for m in messages:
            if m.get("role") == "user":
                preview = m.get("content", "")[:100]
                break
        result.append({
            "session_id": session_id,
            "preview": preview,
            "last_active": last_active,
            "message_count": len(messages),
        })
    return sorted(result, key=lambda x: x["last_active"], reverse=True)

# CalendarAI — AI-Powered Calendar Assistant

CalendarAI is a full-stack AI scheduling assistant that connects to your Google Calendar and lets you manage events through natural conversation. Ask it to list your schedule, create meetings, find free slots, detect conflicts, reschedule, or delete events — all via a chat interface powered by a Groq-hosted LLM with real-time tool calling.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Axios, Framer Motion |
| Backend | Python 3, FastAPI, Uvicorn |
| LLM | Groq API (llama-3.3-70b-versatile) via OpenAI-compatible client |
| Calendar | Google Calendar API v3 |
| Auth | Google OAuth2 → JWT (python-jose) |
| Token Storage | Disk-backed JSON (optionally Fernet-encrypted) |
| Session Storage | SQLite (backend/sessions.db) |

---

## Prerequisites

- **Python 3.11+**
- **Node.js 18+** and npm
- **Google Cloud Project** with:
  - Google Calendar API enabled
  - OAuth 2.0 Client ID (Web application type) with redirect URI `http://localhost:8000/api/auth/callback`
  - Test users added to the OAuth consent screen (if in "Testing" status)
- **Groq API key** from [console.groq.com](https://console.groq.com)

---

## Local Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd calen_cb
```

### 2. Backend

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in `backend/` with all required variables:

```env
# Groq LLM (OpenAI-compatible)
GROQ_API_KEY=gsk_your_groq_api_key_here
LLM_MODEL=llama-3.3-70b-versatile
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MAX_TOKENS=1024

# Google OAuth2
GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-your_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/auth/callback
GOOGLE_SCOPES=https://www.googleapis.com/auth/calendar https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile

# Session / JWT  (MUST be ≥ 32 chars — generate with: python -c "import secrets; print(secrets.token_hex(32))")
JWT_SECRET=your_random_64_hex_chars_here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10080

# App
FRONTEND_URL=http://localhost:5173
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
MAX_CONTEXT_MESSAGES=20

# Demo mode (set to true to use mock data without real Google credentials)
DEMO_MODE=false

# Optional: encrypt tokens.json at rest (32-byte hex key)
# TOKENS_ENCRYPTION_KEY=your_64_hex_chars_here
```

### 3. Frontend

```bash
cd frontend
npm install
```

---

## How to Run

**Terminal 1 — Backend:**

```bash
cd backend
venv\Scripts\activate          # or: source venv/bin/activate
uvicorn main:app --reload
```

Server starts at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

**Terminal 2 — Frontend:**

```bash
cd frontend
npm run dev
```

App opens at `http://localhost:5173`.

---

## Known Limitations

| Area | Status | Detail |
|---|---|---|
| Token expiry | ✅ Auto-refreshed | Google access tokens are now automatically refreshed via `refresh_token` when they expire. Previously required re-login every hour. |
| Chat history | ✅ Persistent | Conversation history is now stored in SQLite (`sessions.db`). Previously was in-memory and lost on every server restart. |
| Token encryption | ✅ Optional | Set `TOKENS_ENCRYPTION_KEY` in `.env` to encrypt `tokens.json` at rest. Plain-text fallback with a logged warning. |
| Multi-user tokens | ⚠️ File-based | All users' Google tokens are stored in a single `tokens.json` file. For production, migrate to a proper database with per-user encryption. |
| Recurring event edits | ⚠️ Basic | Recurrence scope (`this`, `thisAndFollowing`, `all`) is passed to the API but complex RRULE manipulation is not implemented. |
| All-day events | ✅ Supported | All-day events are created using `date` format and correctly listed. |
| Multi-calendar | ✅ Supported | LLM can call `list_calendars` and pass `calendar_id` to any calendar operation. |

---

## Project Structure

```
calen_cb/
├── backend/
│   ├── main.py                          # FastAPI app setup
│   ├── config.py                        # Pydantic settings
│   ├── .env                             # Secrets (not committed)
│   ├── dependencies.py                  # Auth + credential deps
│   ├── routers/
│   │   ├── auth.py                      # Google OAuth flow
│   │   ├── chat.py                      # Chat endpoint + LLM loop
│   │   └── calendar.py                  # Direct calendar REST
│   ├── services/
│   │   ├── llm_service.py               # Groq client + tool executor
│   │   ├── calendar_service.py          # Google Calendar CRUD
│   │   ├── conflict_service.py          # Conflict detection + free slots
│   │   └── session_service.py           # SQLite session store
│   ├── function_definitions/
│   │   └── calendar_functions.py        # LLM tool schemas (7 tools)
│   ├── models/
│   │   ├── calendar.py                  # CalendarEvent, Slot, Conflict
│   │   ├── chat.py                      # ChatRequest, ChatResponse
│   │   └── session.py                   # Message, Session
│   └── utils/
│       ├── token_utils.py               # JWT + token store + refresh
│       └── datetime_utils.py            # Date/time helpers
├── frontend/
│   └── src/
│       ├── api/                         # Axios client + API calls
│       ├── contexts/AuthContext.tsx      # Auth state
│       ├── pages/                       # Landing, Chat, OAuth callback
│       └── components/                  # Chat, Calendar, Layout
└── README.md
```

PRODUCT REQUIREMENTS DOCUMENT

**AI Calendar Assistant**

*Agentic Scheduling Chatbot --- Full-Stack Portfolio Project*

  ----------------------------------- -----------------------------------
  **Version**                         v1.0 --- Implementation Ready

  **Status**                          Final Draft

  **Target Agent**                    Antigravity Agent / Developer

  **Frontend**                        React + TypeScript + Tailwind CSS

  **Backend**                         FastAPI + Python 3.11+

  **LLM**                             GPT-4o via OpenAI Function Calling

  **Calendar**                        Google Calendar API (OAuth2)

  **Author**                          \[Your Name\]
  ----------------------------------- -----------------------------------

*Resume Line: Built an AI Calendar Assistant using GPT-4o function
calling, Google Calendar API, and a production React frontend for
autonomous scheduling, conflict resolution, and natural language date
parsing.*

**1. Project Overview**

**1.1 Executive Summary**

The AI Calendar Assistant is a production-grade, full-stack web
application that lets users manage their Google Calendar entirely
through natural language. The user talks to an AI chatbot; the AI
understands intent, calls the right Calendar API functions, resolves
conflicts, suggests free slots, and confirms actions --- all without the
user touching a calendar UI.

This project is intentionally scoped to be interview-ready: it
demonstrates LLM function calling, OAuth2 integration, async FastAPI
backend, a polished React frontend, and real agentic behaviour --- all
in one coherent codebase.

**1.2 Problem Statement**

Managing a calendar requires switching context to a dedicated app,
navigating date pickers, checking for conflicts manually, and
coordinating across timezones. For busy professionals this is a constant
friction point.

The AI Calendar Assistant collapses all of this into a single chat
interface: type what you want in plain English and it happens.

**1.3 Goals**

-   Natural language scheduling --- no UI forms, no date pickers

-   Function calling architecture --- GPT-4o decides which calendar
    operation to call

-   Full CRUD on Google Calendar --- create, read, update, delete events

-   Autonomous conflict detection and free-slot suggestion

-   Timezone-aware --- handles IST, UTC, cross-timezone meetings

-   Production React frontend --- dark/light theme, mobile-responsive,
    interview-worthy

-   Resume-grade codebase --- clean structure, typed, documented,
    dockerised

**1.4 Resume & Interview Value**

+-----------------------------------------------------------------------+
| RESUME LINE:                                                          |
|                                                                       |
| Built an agentic AI Calendar Assistant using GPT-4o function calling, |
| Google Calendar                                                       |
|                                                                       |
| API (OAuth2), FastAPI, and React/TypeScript. Features autonomous      |
| conflict detection,                                                   |
|                                                                       |
| free-slot suggestion, and timezone handling across a full-stack       |
| production codebase.                                                  |
|                                                                       |
| SKILLS DEMONSTRATED:                                                  |
|                                                                       |
| LLM Function Calling \| OpenAI API \| Google Calendar API \| OAuth2   |
| PKCE                                                                  |
|                                                                       |
| FastAPI + Pydantic \| React + TypeScript \| Tailwind CSS \| React     |
| Query                                                                 |
|                                                                       |
| Async Python \| Docker \| REST API design \| Token Management         |
|                                                                       |
| INTERVIEW TALKING POINTS:                                             |
|                                                                       |
| \- How function calling works vs. tool use vs. RAG                    |
|                                                                       |
| \- How conflict detection is implemented without LLM hallucination    |
|                                                                       |
| \- How OAuth2 PKCE flow works in a SPA                                |
|                                                                       |
| \- How you handle timezone conversion across locales                  |
+-----------------------------------------------------------------------+

**2. System Architecture**

**2.1 High-Level Component Diagram**

The system has 4 layers. Data flows strictly top-down:

  -------------- --------------- ---------------------------- ------------------------
  **Layer**      **Component**   **Technology**               **Responsibility**

  1 --- Client   React SPA       React 18 + TypeScript +      Chat UI, calendar
                                 Tailwind                     miniview, auth flow

  2 --- Gateway  FastAPI Server  Python 3.11 + FastAPI +      REST endpoints, session
                                 Uvicorn                      mgmt, LLM orchestration

  3 --- AI Core  LLM             OpenAI GPT-4o + Function     Intent parsing, function
                 Orchestrator    Calling                      dispatch, response
                                                              synthesis

  4 ---          Google Calendar google-api-python-client +   Event CRUD, free-slot
  Integrations                   OAuth2                       lookup, conflict check
  -------------- --------------- ---------------------------- ------------------------

**2.2 Architecture Decision: Function Calling over Agents**

This project uses OpenAI Function Calling (not LangChain agents) for two
important reasons:

-   Determinism --- Function calling produces structured JSON every
    time. LangChain ReAct can hallucinate tool inputs.

-   Interview clarity --- You can explain exactly how function
    definitions work in the API request. Recruiters understand this
    better than \'I used LangChain\'.

The tradeoff: function calling requires you to manually define each
function schema. This is actually a feature --- it forces you to
understand the contract between LLM and tool.

**2.3 Request Flow --- Step by Step**

This is the exact path every user message takes through the system:

+-----------------------------------------------------------------------+
| USER: \'Schedule a call with Priya tomorrow at 3pm for 1 hour\'       |
|                                                                       |
| Step 1 \[Frontend\] POST /api/chat { session_id, message, timezone:   |
| \'Asia/Kolkata\' }                                                    |
|                                                                       |
| Step 2 \[Backend\] Load conversation history from session store       |
|                                                                       |
| Append user message to history                                        |
|                                                                       |
| Step 3 \[Backend\] Call OpenAI /v1/chat/completions with:             |
|                                                                       |
| \- model: gpt-4o                                                      |
|                                                                       |
| \- messages: full conversation history                                |
|                                                                       |
| \- tools: \[create_event, list_events, find_free_slot,                |
|                                                                       |
| update_event, delete_event, check_conflicts\]                         |
|                                                                       |
| \- tool_choice: auto                                                  |
|                                                                       |
| Step 4 \[GPT-4o\] Returns tool_call:                                  |
|                                                                       |
| { name: \'create_event\',                                             |
|                                                                       |
| arguments: { title: \'Call with Priya\',                              |
|                                                                       |
| date: \'2025-01-11\',                                                 |
|                                                                       |
| start_time: \'15:00\',                                                |
|                                                                       |
| duration_minutes: 60,                                                 |
|                                                                       |
| timezone: \'Asia/Kolkata\' } }                                        |
|                                                                       |
| Step 5 \[Backend\] Execute conflict check BEFORE creating event       |
|                                                                       |
| -\> Fetch existing events for 3pm-4pm tomorrow                        |
|                                                                       |
| -\> No conflicts found                                                |
|                                                                       |
| Step 6 \[Backend\] Call Google Calendar API: events.insert()          |
|                                                                       |
| -\> Returns { event_id: \'abc123\', htmlLink: \'\...\' }              |
|                                                                       |
| Step 7 \[Backend\] Append tool result to messages                     |
|                                                                       |
| Call GPT-4o again for natural language response                       |
|                                                                       |
| Step 8 \[GPT-4o\] Returns: \'Done! I have scheduled a 1-hour call     |
| with Priya                                                            |
|                                                                       |
| for tomorrow at 3:00 PM IST. Event link: \[link\]\'                   |
|                                                                       |
| Step 9 \[Backend\] Return { response, event_created, session_id } to  |
| frontend                                                              |
|                                                                       |
| Step 10 \[Frontend\] Render assistant message + update miniview       |
| calendar                                                              |
+-----------------------------------------------------------------------+

**2.4 Conflict Detection Logic**

Conflict detection is done in Python (server-side), NOT by the LLM. This
is important --- trusting the LLM to detect conflicts will cause
hallucinations.

+-----------------------------------------------------------------------+
| def check_conflict(new_start: datetime, new_end: datetime,            |
|                                                                       |
| existing_events: list\[dict\]) -\> list\[dict\]:                      |
|                                                                       |
| conflicts = \[\]                                                      |
|                                                                       |
| for event in existing_events:                                         |
|                                                                       |
| ev_start = parse_datetime(event\[\'start\'\])                         |
|                                                                       |
| ev_end = parse_datetime(event\[\'end\'\])                             |
|                                                                       |
| \# Standard interval overlap check                                    |
|                                                                       |
| if new_start \< ev_end and new_end \> ev_start:                       |
|                                                                       |
| conflicts.append(event)                                               |
|                                                                       |
| return conflicts                                                      |
|                                                                       |
| \# If conflicts found, return them to the LLM as tool result.         |
|                                                                       |
| \# The LLM then suggests alternatives naturally in its response.      |
+-----------------------------------------------------------------------+

+-----------------------------------------------------------------------+
| Agent Rule: If check_conflict() returns any events, the backend DOES  |
| NOT create the                                                        |
|                                                                       |
| new event. It returns the conflicts to GPT-4o and asks it to suggest  |
| the next 3 free                                                       |
|                                                                       |
| slots. The LLM then presents these options to the user in a friendly  |
| message.                                                              |
+-----------------------------------------------------------------------+

**3. Frontend Specification (React)**

The frontend is a production React SPA --- NOT Streamlit, NOT a
prototype. It must look like a real product that was designed and
shipped.

**3.1 Tech Stack**

  ------------------------ ------------- ------------------------------------------
  **Package**              **Version**   **Purpose**

  react                    18.x          Core UI framework

  typescript               5.x           Type safety across entire codebase

  tailwindcss              3.x           Utility-first styling --- all layout and
                                         colour

  \@tanstack/react-query   5.x           Server state management, caching, loading
                                         states

  axios                    1.x           HTTP client with interceptors for auth
                                         headers

  date-fns                 3.x           Date parsing, formatting, timezone
                                         utilities

  react-router-dom         6.x           SPA routing: /, /chat, /auth/callback

  react-markdown           9.x           Render LLM responses with markdown
                                         formatting

  framer-motion            11.x          Message animations, loading skeletons,
                                         transitions

  lucide-react             latest        Icon set --- calendar, clock, send, user
                                         icons

  vite                     5.x           Build tool --- fast HMR, optimised prod
                                         bundle
  ------------------------ ------------- ------------------------------------------

**3.2 Page & Route Structure**

  ------------------- ------------------ -------------------------------------
  **Route**           **Component**      **Description**

  /                   LandingPage        Marketing page --- hero section,
                                         features, \'Connect Google Calendar\'
                                         CTA

  /auth/callback      OAuthCallback      Handles Google OAuth redirect,
                                         exchanges code for token

  /chat               ChatPage           Main app --- split layout: chat panel
                                         (left) + calendar miniview (right)

  /chat/:session_id   ChatPage           Deep-linked conversation (for
                                         sharing/bookmarking)
  ------------------- ------------------ -------------------------------------

**3.3 ChatPage Layout (Main Interface)**

The ChatPage is the core experience. It uses a two-panel layout:

+-----------------------------------------------------------------------+
| ┌─────────────────────────────────────────────────────────────────┐   |
|                                                                       |
| │ HEADER: \[CalendarAI logo\] \[timezone badge\] \[user avatar\] │    |
|                                                                       |
| ├────────────────────────────┬────────────────────────────────────┤   |
|                                                                       |
| │ │ │                                                                 |
|                                                                       |
| │ CHAT PANEL (60%) │ CALENDAR MINIVIEW (40%) │                        |
|                                                                       |
| │ │ │                                                                 |
|                                                                       |
| │ ┌──────────────────┐ │ \[Month grid --- read-only\] │               |
|                                                                       |
| │ │ assistant msg │ │ \[Today highlighted in blue\] │                 |
|                                                                       |
| │ └──────────────────┘ │ \[Events listed below grid\] │               |
|                                                                       |
| │ ┌──────────────────┐ │ │                                            |
|                                                                       |
| │ │ user msg │ │ TODAY\'S EVENTS │                                    |
|                                                                       |
| │ └──────────────────┘ │ 10:00 Standup │                              |
|                                                                       |
| │ \[typing indicator\...\] │ 14:00 Client call │                      |
|                                                                       |
| │ │ 18:00 Gym │                                                       |
|                                                                       |
| │ │ │                                                                 |
|                                                                       |
| ├────────────────────────────┴────────────────────────────────────┤   |
|                                                                       |
| │ INPUT BAR: \[ type a message\... \] \[attach\] \[mic\] \[send -\>\] |
| │                                                                     |
|                                                                       |
| └─────────────────────────────────────────────────────────────────┘   |
+-----------------------------------------------------------------------+

**3.4 Component Tree**

+-----------------------------------------------------------------------+
| App                                                                   |
|                                                                       |
| ├── Router                                                            |
|                                                                       |
| │ ├── LandingPage                                                     |
|                                                                       |
| │ ├── OAuthCallback                                                   |
|                                                                       |
| │ └── ChatPage                                                        |
|                                                                       |
| │ ├── AppHeader                                                       |
|                                                                       |
| │ │ ├── Logo                                                          |
|                                                                       |
| │ │ ├── TimezoneBadge                                                 |
|                                                                       |
| │ │ └── UserMenu                                                      |
|                                                                       |
| │ ├── ChatPanel                                                       |
|                                                                       |
| │ │ ├── MessageList                                                   |
|                                                                       |
| │ │ │ ├── AssistantMessage (renders markdown)                         |
|                                                                       |
| │ │ │ ├── UserMessage                                                 |
|                                                                       |
| │ │ │ ├── ToolCallIndicator (shows which function was called)         |
|                                                                       |
| │ │ │ └── TypingIndicator                                             |
|                                                                       |
| │ │ └── InputBar                                                      |
|                                                                       |
| │ │ ├── TextareaAutosize                                              |
|                                                                       |
| │ │ ├── SendButton                                                    |
|                                                                       |
| │ │ └── QuickActions (suggested prompts)                              |
|                                                                       |
| │ └── CalendarSidebar                                                 |
|                                                                       |
| │ ├── MiniMonthView                                                   |
|                                                                       |
| │ ├── DayEventList                                                    |
|                                                                       |
| │ └── NewEventModal                                                   |
+-----------------------------------------------------------------------+

**3.5 UI/UX Design Spec**

**Design Direction**

Theme: Dark-first, minimal. Think Linear.app meets Google Calendar. Dark
charcoal background, white text, vivid blue accent (#2563EB). Not a
generic chatbot --- feels like a premium productivity tool.

  ----------------- ---------------------- -------------------------------
  **Token**         **Value**              **Usage**

  \--bg-base        #0F172A (slate-900)    Page background

  \--bg-surface     #1E293B (slate-800)    Card / chat bubble bg

  \--bg-elevated    #334155 (slate-700)    Input bar, hover states

  \--accent-blue    #2563EB                CTAs, selected day, send button

  \--accent-teal    #0D9488                Success messages, event chips

  \--text-primary   #F1F5F9                Main text

  \--text-muted     #94A3B8                Timestamps, secondary info

  \--border         #334155                Dividers, card borders
  ----------------- ---------------------- -------------------------------

**Typography**

-   Display/Headings --- \'Plus Jakarta Sans\' (Google Fonts, weight
    600-700)

-   Body / Chat --- \'Inter\' (weight 400-500, 15px, line-height 1.7)

-   Timestamps / Meta --- Inter 12px, text-muted

-   Code blocks in LLM responses --- \'JetBrains Mono\' 13px

**Message Bubble Styles**

  ---------------- ---------------- ---------------- --------------- ------------------
  **Message Type** **Background**   **Border**       **Alignment**   **Special**

  User message     bg-accent-blue   none             right-aligned   No avatar

  Assistant        bg-surface       1px border       left-aligned    Shows AI avatar
  message                           left-teal                        

  Tool call        bg-elevated      dashed border    left-aligned    Shows function
  indicator                                                          name + icon

  Error message    bg-red-900/30    border-red-500   left-aligned    Retry button

  System message   transparent      none             center          Small caps, muted
  ---------------- ---------------- ---------------- --------------- ------------------

**Quick Actions (Suggested Prompts)**

When the chat is empty, display 4 suggestion chips above the input bar:

-   What\'s on my calendar today?

-   Schedule a meeting for tomorrow at 2pm

-   Find me a free 1-hour slot this week

-   Move my next meeting to Friday afternoon

**ToolCallIndicator Component**

+-----------------------------------------------------------------------+
| This is the most important UI differentiator. When the LLM calls a    |
| function, show a                                                      |
|                                                                       |
| small collapsed row ABOVE the assistant response bubble:              |
|                                                                       |
| \[calendar-icon\] Called create_event -\> \'Team standup tomorrow     |
| 10am\' \[chevron\]                                                    |
|                                                                       |
| Clicking it expands to show the full JSON arguments. This makes the   |
| AI\'s reasoning                                                       |
|                                                                       |
| visible and is what you demo in interviews to prove you understand    |
| function calling.                                                     |
+-----------------------------------------------------------------------+

**3.6 State Management**

Use React Query for all server state. Use React Context only for auth
state. No Redux.

  ------------------ --------------------- -------------------------------
  **State**          **Where Stored**      **Why**

  Auth token / user  React Context +       Persists across page refresh
  info               localStorage          

  Chat messages      React Query + local   Optimistic updates,
                     useState              auto-refetch

  Calendar events    React Query (5min     Avoid hammering Google API
                     cache)                

  Selected date      useState in           Local UI state only
  (miniview)         CalendarSidebar       

  Typing indicator   useState in ChatPanel Transient, no caching needed

  Session ID         URL param +           Enables deep linking
                     sessionStorage        
  ------------------ --------------------- -------------------------------

**3.7 API Integration Layer (frontend/src/api/)**

+-----------------------------------------------------------------------+
| // api/client.ts --- Axios instance with interceptors                 |
|                                                                       |
| const client = axios.create({ baseURL: import.meta.env.VITE_API_URL   |
| });                                                                   |
|                                                                       |
| client.interceptors.request.use(cfg =\> {                             |
|                                                                       |
| cfg.headers.Authorization = \`Bearer \${getToken()}\`;                |
|                                                                       |
| return cfg;                                                           |
|                                                                       |
| });                                                                   |
|                                                                       |
| // api/chat.ts                                                        |
|                                                                       |
| export async function sendMessage(payload: ChatRequest):              |
| Promise\<ChatResponse\> {                                             |
|                                                                       |
| const { data } = await client.post(\'/chat\', payload);               |
|                                                                       |
| return data;                                                          |
|                                                                       |
| }                                                                     |
|                                                                       |
| // api/calendar.ts                                                    |
|                                                                       |
| export async function getEvents(date: string):                        |
| Promise\<CalendarEvent\[\]\> {                                        |
|                                                                       |
| const { data } = await                                                |
| client.get(\`/calendar/events?date=\${date}\`);                       |
|                                                                       |
| return data.events;                                                   |
|                                                                       |
| }                                                                     |
+-----------------------------------------------------------------------+

**4. Backend Specification (FastAPI)**

**4.1 Tech Stack**

  -------------------------- ------------- -------------------------------------
  **Package**                **Version**   **Purpose**

  fastapi                    0.111+        Web framework --- async routes,
                                           dependency injection

  uvicorn                    0.29+         ASGI server

  pydantic                   v2            Request/response validation, settings
                                           management

  openai                     1.x           GPT-4o API client with function
                                           calling

  google-api-python-client   2.x           Google Calendar API calls

  google-auth-oauthlib       1.x           OAuth2 flow for Google

  python-jose                3.x           JWT session tokens

  redis                      5.x           Session store in production;
                             (optional)    in-memory dict for dev

  python-dateutil            2.x           Robust date/time parsing

  pytz                       2024.x        Timezone conversions

  httpx                      0.27+         Async HTTP (testing)

  pytest + pytest-asyncio    latest        Test suite
  -------------------------- ------------- -------------------------------------

**4.2 Project Folder Structure**

+-----------------------------------------------------------------------+
| backend/                                                              |
|                                                                       |
| ├── main.py \# FastAPI app, CORS, router registration                 |
|                                                                       |
| ├── config.py \# Pydantic Settings --- all env vars                   |
|                                                                       |
| ├── dependencies.py \# get_current_user(), get_google_creds()         |
|                                                                       |
| │                                                                     |
|                                                                       |
| ├── routers/                                                          |
|                                                                       |
| │ ├── auth.py \# GET /auth/google, GET /auth/callback                 |
|                                                                       |
| │ ├── chat.py \# POST /chat (main endpoint)                           |
|                                                                       |
| │ └── calendar.py \# GET /calendar/events, GET /calendar/free-slots   |
|                                                                       |
| │                                                                     |
|                                                                       |
| ├── services/                                                         |
|                                                                       |
| │ ├── llm_service.py \# OpenAI client, function calling orchestration |
|                                                                       |
| │ ├── calendar_service.py \# Google Calendar CRUD wrappers            |
|                                                                       |
| │ ├── conflict_service.py \# Conflict detection, free-slot algorithm  |
|                                                                       |
| │ └── session_service.py \# Conversation history store                |
|                                                                       |
| │                                                                     |
|                                                                       |
| ├── function_definitions/                                             |
|                                                                       |
| │ └── calendar_functions.py \# All 6 OpenAI function schemas (JSON)   |
|                                                                       |
| │                                                                     |
|                                                                       |
| ├── models/                                                           |
|                                                                       |
| │ ├── chat.py \# ChatRequest, ChatResponse Pydantic models            |
|                                                                       |
| │ ├── calendar.py \# CalendarEvent, Slot, Conflict models             |
|                                                                       |
| │ └── session.py \# Session model                                     |
|                                                                       |
| │                                                                     |
|                                                                       |
| ├── utils/                                                            |
|                                                                       |
| │ ├── datetime_utils.py \# Parse NL dates, timezone conversion        |
|                                                                       |
| │ └── token_utils.py \# Google token refresh logic                    |
|                                                                       |
| │                                                                     |
|                                                                       |
| └── tests/                                                            |
|                                                                       |
| ├── test_chat.py                                                      |
|                                                                       |
| ├── test_conflict.py                                                  |
|                                                                       |
| └── test_calendar_service.py                                          |
+-----------------------------------------------------------------------+

**4.3 API Endpoint Reference**

  ------------ ----------------------------- ---------- ----------------------------------
  **Method**   **Path**                      **Auth**   **Description**

  GET          /auth/google                  None       Redirects to Google OAuth consent
                                                        screen

  GET          /auth/callback                None       Exchanges code for tokens; sets
                                                        session; redirects to /chat

  GET          /auth/me                      Bearer JWT Returns current user profile +
                                                        calendar email

  POST         /auth/logout                  Bearer JWT Clears session and Google tokens

  POST         /chat                         Bearer JWT Main chat endpoint ---
                                                        orchestrates LLM + calendar
                                                        actions

  GET          /chat/history/{session_id}    Bearer JWT Returns full message history for a
                                                        session

  DELETE       /chat/history/{session_id}    Bearer JWT Clears conversation history

  GET          /calendar/events              Bearer JWT List events for a date range

  GET          /calendar/free-slots          Bearer JWT Return available slots for a date

  POST         /calendar/events              Bearer JWT Direct event creation (bypasses
                                                        LLM)

  DELETE       /calendar/events/{event_id}   Bearer JWT Delete a specific event
  ------------ ----------------------------- ---------- ----------------------------------

**4.4 POST /chat --- Full Implementation Spec**

**Request Schema**

+-----------------------------------------------------------------------+
| class ChatRequest(BaseModel):                                         |
|                                                                       |
| session_id: str \# UUID --- identifies conversation thread            |
|                                                                       |
| message: str \# User\'s natural language input                        |
|                                                                       |
| timezone: str = \'Asia/Kolkata\' \# IANA timezone string              |
|                                                                       |
| context_window: int = 20 \# How many past messages to send to LLM     |
+-----------------------------------------------------------------------+

**Response Schema**

+-----------------------------------------------------------------------+
| class ChatResponse(BaseModel):                                        |
|                                                                       |
| response: str \# LLM natural language reply                           |
|                                                                       |
| session_id: str                                                       |
|                                                                       |
| tool_calls: list\[ToolCallRecord\] \# Which functions were called     |
| (for UI)                                                              |
|                                                                       |
| events_affected: list\[CalendarEvent\] \# Events                      |
| created/updated/deleted                                               |
|                                                                       |
| suggested_slots: list\[Slot\] \| None \# Populated when conflict      |
| found                                                                 |
|                                                                       |
| error: str \| None                                                    |
|                                                                       |
| class ToolCallRecord(BaseModel):                                      |
|                                                                       |
| function_name: str \# e.g. \'create_event\'                           |
|                                                                       |
| arguments: dict \# Raw args the LLM generated                         |
|                                                                       |
| result: dict \# What the function returned                            |
|                                                                       |
| duration_ms: int \# Execution time for debugging                      |
+-----------------------------------------------------------------------+

**Handler Logic (pseudo-code)**

+-----------------------------------------------------------------------+
| \@router.post(\'/chat\')                                              |
|                                                                       |
| async def chat(req: ChatRequest, user=Depends(get_current_user)):     |
|                                                                       |
| \# 1. Load history                                                    |
|                                                                       |
| history = session_service.get_history(req.session_id,                 |
| req.context_window)                                                   |
|                                                                       |
| \# 2. Append user message                                             |
|                                                                       |
| history.append({ \'role\': \'user\', \'content\': req.message })      |
|                                                                       |
| \# 3. First LLM call --- may return tool_calls or direct response     |
|                                                                       |
| response = await llm_service.call(                                    |
|                                                                       |
| messages=history,                                                     |
|                                                                       |
| tools=CALENDAR_FUNCTION_DEFINITIONS,                                  |
|                                                                       |
| tool_choice=\'auto\'                                                  |
|                                                                       |
| )                                                                     |
|                                                                       |
| tool_calls_made = \[\]                                                |
|                                                                       |
| \# 4. Handle tool calls in a loop (LLM may chain multiple calls)      |
|                                                                       |
| while response.choices\[0\].finish_reason == \'tool_calls\':          |
|                                                                       |
| tool_call = response.choices\[0\].message.tool_calls\[0\]             |
|                                                                       |
| fn_name = tool_call.function.name                                     |
|                                                                       |
| fn_args = json.loads(tool_call.function.arguments)                    |
|                                                                       |
| \# 5. Execute the calendar function                                   |
|                                                                       |
| result = await execute_calendar_function(fn_name, fn_args,            |
| user.google_creds)                                                    |
|                                                                       |
| tool_calls_made.append(ToolCallRecord(function_name=fn_name, \...))   |
|                                                                       |
| \# 6. Append tool result to history                                   |
|                                                                       |
| history.append({ \'role\': \'assistant\', \'tool_calls\':             |
| \[tool_call\] })                                                      |
|                                                                       |
| history.append({ \'role\': \'tool\', \'tool_call_id\': tool_call.id,  |
| \'content\': str(result) })                                           |
|                                                                       |
| \# 7. Call LLM again with result                                      |
|                                                                       |
| response = await llm_service.call(messages=history,                   |
| tools=CALENDAR_FUNCTION_DEFINITIONS)                                  |
|                                                                       |
| \# 8. Save final history                                              |
|                                                                       |
| history.append({ \'role\': \'assistant\', \'content\':                |
| response.choices\[0\].message.content })                              |
|                                                                       |
| session_service.save_history(req.session_id, history)                 |
|                                                                       |
| return ChatResponse(response=response.choices\[0\].message.content,   |
| \...)                                                                 |
+-----------------------------------------------------------------------+

**5. OpenAI Function Definitions**

These are the exact JSON schemas passed to GPT-4o in the tools
parameter. The LLM reads these descriptions to decide which function to
call. Description quality directly affects accuracy.

**5.1 create_event**

+-----------------------------------------------------------------------+
| {                                                                     |
|                                                                       |
| \'name\': \'create_event\',                                           |
|                                                                       |
| \'description\': \'Creates a new event on the user Google Calendar.   |
| Use when the user                                                     |
|                                                                       |
| wants to schedule, book, add, or set a meeting, reminder, or          |
| appointment.                                                          |
|                                                                       |
| Always check for conflicts first using check_conflicts.\',            |
|                                                                       |
| \'parameters\': {                                                     |
|                                                                       |
| \'type\': \'object\',                                                 |
|                                                                       |
| \'properties\': {                                                     |
|                                                                       |
| \'title\': { \'type\': \'string\', \'description\': \'Event           |
| title/name\' },                                                       |
|                                                                       |
| \'date\': { \'type\': \'string\', \'description\': \'Date in          |
| YYYY-MM-DD\' },                                                       |
|                                                                       |
| \'start_time\': { \'type\': \'string\', \'description\': \'Start time |
| in HH:MM 24h\' },                                                     |
|                                                                       |
| \'duration_minutes\': { \'type\': \'integer\', \'description\':       |
| \'Duration in minutes, default 60\' },                                |
|                                                                       |
| \'description\': { \'type\': \'string\', \'description\': \'Optional  |
| event body/notes\' },                                                 |
|                                                                       |
| \'attendees\': { \'type\': \'array\', \'items\': { \'type\':          |
| \'string\' },                                                         |
|                                                                       |
| \'description\': \'List of attendee email addresses\' },              |
|                                                                       |
| \'timezone\': { \'type\': \'string\', \'description\': \'IANA         |
| timezone, e.g. Asia/Kolkata\' },                                      |
|                                                                       |
| \'recurrence\': { \'type\': \'string\', \'enum\':                     |
| \[\'none\',\'daily\',\'weekly\',\'monthly\'\],                        |
|                                                                       |
| \'description\': \'Recurrence rule, default none\' }                  |
|                                                                       |
| },                                                                    |
|                                                                       |
| \'required\': \[\'title\', \'date\', \'start_time\', \'timezone\'\]   |
|                                                                       |
| }                                                                     |
|                                                                       |
| }                                                                     |
+-----------------------------------------------------------------------+

**5.2 list_events**

+-----------------------------------------------------------------------+
| {                                                                     |
|                                                                       |
| \'name\': \'list_events\',                                            |
|                                                                       |
| \'description\': \'Lists events on the user calendar for a given date |
| or date range.                                                        |
|                                                                       |
| Use when user asks: what is on my calendar, what do I have today,     |
|                                                                       |
| show my schedule, what meetings do I have.\',                         |
|                                                                       |
| \'parameters\': {                                                     |
|                                                                       |
| \'properties\': {                                                     |
|                                                                       |
| \'date\': { \'type\': \'string\', \'description\': \'Single date      |
| YYYY-MM-DD\' },                                                       |
|                                                                       |
| \'start_date\': { \'type\': \'string\', \'description\': \'Range      |
| start if multi-day query\' },                                         |
|                                                                       |
| \'end_date\': { \'type\': \'string\', \'description\': \'Range end if |
| multi-day query\' },                                                  |
|                                                                       |
| \'max_results\':{ \'type\': \'integer\', \'description\': \'Max       |
| events to return, default 10\' }                                      |
|                                                                       |
| },                                                                    |
|                                                                       |
| \'required\': \[\]                                                    |
|                                                                       |
| }                                                                     |
|                                                                       |
| }                                                                     |
+-----------------------------------------------------------------------+

**5.3 check_conflicts**

+-----------------------------------------------------------------------+
| {                                                                     |
|                                                                       |
| \'name\': \'check_conflicts\',                                        |
|                                                                       |
| \'description\': \'Checks whether a proposed time slot conflicts with |
| existing calendar                                                     |
|                                                                       |
| events. ALWAYS call this before create_event. Returns list of         |
|                                                                       |
| conflicting events, empty list if slot is free.\',                    |
|                                                                       |
| \'parameters\': {                                                     |
|                                                                       |
| \'properties\': {                                                     |
|                                                                       |
| \'date\': { \'type\': \'string\', \'description\': \'Date             |
| YYYY-MM-DD\' },                                                       |
|                                                                       |
| \'start_time\': { \'type\': \'string\', \'description\': \'Proposed   |
| start HH:MM\' },                                                      |
|                                                                       |
| \'duration_minutes\': { \'type\': \'integer\', \'description\':       |
| \'Proposed duration\' },                                              |
|                                                                       |
| \'timezone\': { \'type\': \'string\' }                                |
|                                                                       |
| },                                                                    |
|                                                                       |
| \'required\': \[\'date\', \'start_time\', \'duration_minutes\',       |
| \'timezone\'\]                                                        |
|                                                                       |
| }                                                                     |
|                                                                       |
| }                                                                     |
+-----------------------------------------------------------------------+

**5.4 find_free_slot**

+-----------------------------------------------------------------------+
| {                                                                     |
|                                                                       |
| \'name\': \'find_free_slot\',                                         |
|                                                                       |
| \'description\': \'Finds the next available free time slots in the    |
| user calendar.                                                        |
|                                                                       |
| Use when user asks: find a free slot, when am I free, suggest a time. |
|                                                                       |
| Returns top 3 available slots.\',                                     |
|                                                                       |
| \'parameters\': {                                                     |
|                                                                       |
| \'properties\': {                                                     |
|                                                                       |
| \'date\': { \'type\': \'string\', \'description\': \'Preferred date   |
| YYYY-MM-DD\' },                                                       |
|                                                                       |
| \'duration_minutes\': { \'type\': \'integer\', \'description\':       |
| \'Required slot length, default 60\' },                               |
|                                                                       |
| \'working_hours_start\': { \'type\': \'string\', \'default\':         |
| \'09:00\' },                                                          |
|                                                                       |
| \'working_hours_end\': { \'type\': \'string\', \'default\': \'18:00\' |
| },                                                                    |
|                                                                       |
| \'days_to_search\': { \'type\': \'integer\', \'description\': \'How   |
| many days ahead to search, default 5\' }                              |
|                                                                       |
| },                                                                    |
|                                                                       |
| \'required\': \[\'duration_minutes\'\]                                |
|                                                                       |
| }                                                                     |
|                                                                       |
| }                                                                     |
+-----------------------------------------------------------------------+

**5.5 update_event**

+-----------------------------------------------------------------------+
| {                                                                     |
|                                                                       |
| \'name\': \'update_event\',                                           |
|                                                                       |
| \'description\': \'Updates an existing calendar event --- change      |
| time, title, duration, or                                             |
|                                                                       |
| attendees. Use when user says: move, reschedule, change, update,      |
| edit.                                                                 |
|                                                                       |
| Requires event_id from a prior list_events call.\',                   |
|                                                                       |
| \'parameters\': {                                                     |
|                                                                       |
| \'properties\': {                                                     |
|                                                                       |
| \'event_id\': { \'type\': \'string\', \'description\': \'Google       |
| Calendar event ID\' },                                                |
|                                                                       |
| \'new_date\': { \'type\': \'string\' },                               |
|                                                                       |
| \'new_start_time\': { \'type\': \'string\' },                         |
|                                                                       |
| \'new_duration_minutes\': { \'type\': \'integer\' },                  |
|                                                                       |
| \'new_title\': { \'type\': \'string\' }                               |
|                                                                       |
| },                                                                    |
|                                                                       |
| \'required\': \[\'event_id\'\]                                        |
|                                                                       |
| }                                                                     |
|                                                                       |
| }                                                                     |
+-----------------------------------------------------------------------+

**5.6 delete_event**

+-----------------------------------------------------------------------+
| {                                                                     |
|                                                                       |
| \'name\': \'delete_event\',                                           |
|                                                                       |
| \'description\': \'Deletes a calendar event. Use when user says       |
| cancel, remove, delete.                                               |
|                                                                       |
| Always confirm with user before deleting by asking in your response.  |
|                                                                       |
| Requires event_id.\',                                                 |
|                                                                       |
| \'parameters\': {                                                     |
|                                                                       |
| \'properties\': {                                                     |
|                                                                       |
| \'event_id\': { \'type\': \'string\', \'description\': \'Google       |
| Calendar event ID\' },                                                |
|                                                                       |
| \'confirmed\': { \'type\': \'boolean\', \'description\': \'True if    |
| user already confirmed deletion\' }                                   |
|                                                                       |
| },                                                                    |
|                                                                       |
| \'required\': \[\'event_id\', \'confirmed\'\]                         |
|                                                                       |
| }                                                                     |
|                                                                       |
| }                                                                     |
+-----------------------------------------------------------------------+

**6. Data Models & Schemas**

**6.1 Core Pydantic Models**

+-----------------------------------------------------------------------+
| \# models/calendar.py                                                 |
|                                                                       |
| class CalendarEvent(BaseModel):                                       |
|                                                                       |
| event_id: str                                                         |
|                                                                       |
| title: str                                                            |
|                                                                       |
| date: date                                                            |
|                                                                       |
| start_time: time                                                      |
|                                                                       |
| end_time: time                                                        |
|                                                                       |
| duration_minutes: int                                                 |
|                                                                       |
| timezone: str                                                         |
|                                                                       |
| description: str \| None = None                                       |
|                                                                       |
| attendees: list\[str\] = \[\]                                         |
|                                                                       |
| html_link: str \| None = None                                         |
|                                                                       |
| is_all_day: bool = False                                              |
|                                                                       |
| recurrence: str = \'none\'                                            |
|                                                                       |
| class Slot(BaseModel):                                                |
|                                                                       |
| date: date                                                            |
|                                                                       |
| start_time: time                                                      |
|                                                                       |
| end_time: time                                                        |
|                                                                       |
| timezone: str                                                         |
|                                                                       |
| duration_minutes: int                                                 |
|                                                                       |
| class ConflictResult(BaseModel):                                      |
|                                                                       |
| has_conflict: bool                                                    |
|                                                                       |
| conflicting_events: list\[CalendarEvent\]                             |
|                                                                       |
| suggested_slots: list\[Slot\] \# auto-populated if has_conflict=True  |
+-----------------------------------------------------------------------+

**6.2 Session & Message Models**

+-----------------------------------------------------------------------+
| \# models/session.py                                                  |
|                                                                       |
| class Message(BaseModel):                                             |
|                                                                       |
| role: Literal\[\'user\', \'assistant\', \'tool\', \'system\'\]        |
|                                                                       |
| content: str \| None = None                                           |
|                                                                       |
| tool_calls: list\[dict\] \| None = None                               |
|                                                                       |
| tool_call_id: str \| None = None                                      |
|                                                                       |
| timestamp: datetime = Field(default_factory=datetime.utcnow)          |
|                                                                       |
| class Session(BaseModel):                                             |
|                                                                       |
| session_id: str                                                       |
|                                                                       |
| user_id: str                                                          |
|                                                                       |
| messages: list\[Message\] = \[\]                                      |
|                                                                       |
| created_at: datetime                                                  |
|                                                                       |
| last_active: datetime                                                 |
|                                                                       |
| timezone: str = \'Asia/Kolkata\'                                      |
+-----------------------------------------------------------------------+

**6.3 Environment Variables (.env)**

+-----------------------------------------------------------------------+
| \# OpenAI                                                             |
|                                                                       |
| OPENAI_API_KEY=sk-\...                                                |
|                                                                       |
| OPENAI_MODEL=gpt-4o                                                   |
|                                                                       |
| OPENAI_MAX_TOKENS=1000                                                |
|                                                                       |
| \# Google OAuth2                                                      |
|                                                                       |
| GOOGLE_CLIENT_ID=\....apps.googleusercontent.com                      |
|                                                                       |
| GOOGLE_CLIENT_SECRET=GOCSPX-\...                                      |
|                                                                       |
| GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback               |
|                                                                       |
| GOOGLE_SCOPES=https://www.googleapis.com/auth/calendar                |
|                                                                       |
| \# Session                                                            |
|                                                                       |
| JWT_SECRET=your-random-256bit-secret                                  |
|                                                                       |
| JWT_ALGORITHM=HS256                                                   |
|                                                                       |
| JWT_EXPIRE_MINUTES=10080 \# 7 days                                    |
|                                                                       |
| \# App                                                                |
|                                                                       |
| FRONTEND_URL=http://localhost:5173                                    |
|                                                                       |
| ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000           |
|                                                                       |
| MAX_CONTEXT_MESSAGES=20                                               |
|                                                                       |
| \# Optional Redis (for production sessions)                           |
|                                                                       |
| REDIS_URL=redis://localhost:6379/0                                    |
+-----------------------------------------------------------------------+

**7. Authentication Flow (OAuth2)**

**7.1 Google OAuth2 Flow**

The app uses Google OAuth2 Authorization Code flow. The backend handles
the token exchange so the client secret never reaches the browser.

+-----------------------------------------------------------------------+
| Step 1 User clicks \'Connect Google Calendar\' on landing page        |
|                                                                       |
| Step 2 Frontend calls GET /auth/google                                |
|                                                                       |
| Backend generates auth URL with scopes:                               |
|                                                                       |
| https://www.googleapis.com/auth/calendar                              |
|                                                                       |
| https://www.googleapis.com/auth/userinfo.email                        |
|                                                                       |
| Backend redirects user to Google consent screen                       |
|                                                                       |
| Step 3 User grants permission on Google                               |
|                                                                       |
| Google redirects to: GET /auth/callback?code=XXXX                     |
|                                                                       |
| Step 4 Backend exchanges code for tokens:                             |
|                                                                       |
| POST https://oauth2.googleapis.com/token                              |
|                                                                       |
| { code, client_id, client_secret, redirect_uri, grant_type }          |
|                                                                       |
| Response: { access_token, refresh_token, expires_in }                 |
|                                                                       |
| Step 5 Backend creates JWT for the session:                           |
|                                                                       |
| { user_id, email, google_access_token_encrypted }                     |
|                                                                       |
| Stores refresh_token in server-side session (never sent to client)    |
|                                                                       |
| Step 6 Backend redirects to: {FRONTEND_URL}/chat?token=JWT            |
|                                                                       |
| Step 7 Frontend stores JWT in localStorage                            |
|                                                                       |
| All subsequent API calls: Authorization: Bearer {JWT}                 |
|                                                                       |
| Step 8 When Google access token expires (1 hour):                     |
|                                                                       |
| Backend auto-refreshes using stored refresh_token                     |
|                                                                       |
| User never sees a re-auth prompt                                      |
+-----------------------------------------------------------------------+

**7.2 Token Refresh Logic**

+-----------------------------------------------------------------------+
| \# utils/token_utils.py                                               |
|                                                                       |
| async def get_valid_google_credentials(user_id: str) -\> Credentials: |
|                                                                       |
| creds = load_credentials_from_session(user_id)                        |
|                                                                       |
| if creds.expired and creds.refresh_token:                             |
|                                                                       |
| creds.refresh(Request())                                              |
|                                                                       |
| save_credentials_to_session(user_id, creds)                           |
|                                                                       |
| return creds                                                          |
|                                                                       |
| \# This is called as a FastAPI dependency:                            |
|                                                                       |
| \# async def chat(creds=Depends(get_valid_google_credentials)): \...  |
+-----------------------------------------------------------------------+

**8. Feature Workflows**

**8.1 Create Event (Happy Path)**

  ---------- ----------- ---------------------------- --------------------------------------
  **Step**   **Actor**   **Action**                   **Output**

  1          User        Types: \'Book a dentist      Message sent to /chat
                         appointment next Monday at   
                         11am for 45 mins\'           

  2          LLM         Parses \'next Monday\'       Function call:
                         relative to today\'s date    check_conflicts(date=\'2025-01-13\',
                                                      start=\'11:00\', duration=45)

  3          Backend     Calls Google Calendar API:   Returns: \[\] (no conflicts)
                         list events 11:00-11:45 on   
                         Jan 13                       

  4          LLM         Sees empty conflicts list;   Function call:
                         calls create_event           create_event(title=\'Dentist\',
                                                      date=\'2025-01-13\',
                                                      start_time=\'11:00\',
                                                      duration_minutes=45)

  5          Backend     Calls Google Calendar API:   Returns: { event_id, html_link }
                         events.insert()              

  6          LLM         Synthesises natural response Returns: \'Done! Dentist appointment
                                                      booked for Monday Jan 13 at 11:00 AM
                                                      for 45 minutes.\'

  7          Frontend    Renders assistant message +  UI updated
                         ToolCallIndicator +          
                         refreshes miniview           
  ---------- ----------- ---------------------------- --------------------------------------

**8.2 Create Event --- Conflict Detected**

  ---------- ----------- ------------------------------------ -----------------------------
  **Step**   **Actor**   **Action**                           **Output**

  1          User        \'Schedule team sync tomorrow at     Request to /chat
                         2pm\'                                

  2          LLM         Calls                                Function call
                         check_conflicts(date=\'tomorrow\',   
                         start=\'14:00\', duration=60)        

  3          Backend     Fetches events; finds \'Client       Returns: \[{ title: \'Client
                         Demo\' 13:30-15:00                   Demo\', start: \'13:30\',
                                                              end: \'15:00\' }\]

  4          Backend     Runs find_free_slot() automatically  Returns: \[\'15:30\',
                         for 3 alternatives                   \'16:00\', \'09:00 next
                                                              day\'\]

  5          LLM         Does NOT create event. Presents      Returns: \'You have a Client
                         conflict + alternatives              Demo at 1:30 PM. How about
                                                              3:30 PM, 4:00 PM, or 9:00 AM
                                                              on Thursday?\'

  6          User        \'3:30pm works\'                     Follow-up message

  7          LLM         Calls create_event at 15:30 (no      Event created at 3:30 PM
                         conflict check needed again)         
  ---------- ----------- ------------------------------------ -----------------------------

**8.3 Update / Reschedule Event**

  ---------- ----------- -------------------------------- -----------------------------
  **Step**   **Actor**   **Action**                       **Output**

  1          User        \'Move my 5pm meeting today to   Request to /chat
                         Friday\'                         

  2          LLM         Needs event_id --- calls         Returns events list including
                         list_events(date=\'today\')      5pm event with id

  3          LLM         Calls check_conflicts for Friday No conflicts found
                         5pm slot                         

  4          LLM         Calls                            Google Calendar API patch
                         update_event(event_id=\'xyz\',   call
                         new_date=\'Friday\',             
                         new_start_time=\'17:00\')        

  5          Backend     Calls events.patch() with new    Returns updated event
                         start/end                        

  6          LLM         Confirms to user                 \'Done --- moved your 5:00 PM
                                                          meeting to this Friday at
                                                          5:00 PM.\'
  ---------- ----------- -------------------------------- -----------------------------

**8.4 Natural Language Date Parsing**

The LLM handles relative date parsing. The backend validates and
normalises using python-dateutil. The system prompt tells the LLM
today\'s date and the user\'s timezone so it can resolve relative
expressions.

  ------------------ ---------------------- ------------------------------
  **User says**      **LLM resolves to**    **Notes**

  \'tomorrow\'       today + 1 day          Injected from system prompt
                     (YYYY-MM-DD)           context

  \'next Monday\'    Next occurrence of     LLM reasoning
                     Monday after today     

  \'end of this      Coming Friday          LLM reasoning
  week\'                                    

  \'in 2 hours\'     current time + 2h      Backend uses pytz for current
                                            local time

  \'this afternoon\' 14:00 - 18:00 window   LLM picks midpoint; user can
                                            confirm

  \'morning\'        09:00 default start    Configurable in system prompt
  ------------------ ---------------------- ------------------------------

**9. LLM System Prompt**

The system prompt is critical. It controls behaviour, persona, and
guardrails. This runs as the first message in every conversation.

+-----------------------------------------------------------------------+
| You are CalendarAI, a professional and efficient AI scheduling        |
| assistant. You help                                                   |
|                                                                       |
| users manage their Google Calendar through natural conversation.      |
|                                                                       |
| CONTEXT:                                                              |
|                                                                       |
| \- Today\'s date: {today} (YYYY-MM-DD)                                |
|                                                                       |
| \- Current time: {current_time}                                       |
|                                                                       |
| \- User timezone: {timezone}                                          |
|                                                                       |
| \- User name: {user_name}                                             |
|                                                                       |
| BEHAVIOUR RULES:                                                      |
|                                                                       |
| 1\. ALWAYS call check_conflicts before creating any event.            |
|                                                                       |
| 2\. If a conflict exists, DO NOT create the event.                    |
|                                                                       |
| Instead, present the conflict and suggest 3 free alternatives.        |
|                                                                       |
| 3\. ALWAYS call list_events before update_event or delete_event to    |
| get event_id.                                                         |
|                                                                       |
| 4\. Before deleting any event, ask for confirmation unless            |
| confirmed=True.                                                       |
|                                                                       |
| 5\. For vague times (\'morning\', \'afternoon\'), pick a reasonable   |
| default                                                               |
|                                                                       |
| and mention it in your response so the user can correct you.          |
|                                                                       |
| 6\. For recurring events, always confirm the recurrence pattern.      |
|                                                                       |
| 7\. Never guess an event_id. Always retrieve it from list_events      |
| first.                                                                |
|                                                                       |
| RESPONSE FORMAT:                                                      |
|                                                                       |
| \- Be concise. 1-3 sentences for confirmations.                       |
|                                                                       |
| \- For listing events, use a clean markdown table or bulleted list.   |
|                                                                       |
| \- For free slots, list as: \'- 10:00 AM - 11:00 AM (Monday Jan 13)\' |
|                                                                       |
| \- Always mention the timezone when confirming a scheduled time.      |
|                                                                       |
| \- Use the user\'s first name occasionally for warmth, not every      |
| message.                                                              |
|                                                                       |
| SCOPE LIMITS:                                                         |
|                                                                       |
| \- Only answer calendar-related questions.                            |
|                                                                       |
| \- If the user asks something unrelated, politely redirect to         |
| calendar tasks.                                                       |
+-----------------------------------------------------------------------+

**10. Build Order & Implementation Guide**

**10.1 Phase Plan**

  ----------- --------------- ------------------------------------ ------------
  **Phase**   **Name**        **Deliverables**                     **Est.
                                                                   Time**

  Phase 1     Backend         FastAPI app, /health, /auth stub,    1 day
              skeleton        Pydantic models, config              

  Phase 2     Google OAuth    Full auth flow, token storage,       1-2 days
                              /auth/me working                     

  Phase 3     Calendar        list_events, create_event,           1-2 days
              Service         update_event, delete_event wrappers  

  Phase 4     LLM Integration OpenAI function calling, /chat       2 days
                              endpoint, session history            

  Phase 5     Conflict Engine check_conflicts(), find_free_slot()  1 day
                              algorithm, wired into /chat          

  Phase 6     React Frontend  Vite+TS setup, routing, ChatPage     2 days
                              layout, API client                   

  Phase 7     Chat UI         MessageList, InputBar,               2 days
                              TypingIndicator, ToolCallIndicator   

  Phase 8     Calendar        MiniMonthView, DayEventList,         1-2 days
              Sidebar         real-time refresh on events          

  Phase 9     Polish          Dark theme, animations, mobile       1-2 days
                              responsive, error states             

  Phase 10    Deploy + Demo   Docker Compose, README, demo video   1 day
                              recording                            
  ----------- --------------- ------------------------------------ ------------

Total: \~14-18 working days at 3-4 hours/day.

**10.2 Step-by-Step Build Instructions**

**Phase 1 --- Backend Skeleton**

1.  Create repo: git init calendar-ai && cd calendar-ai

2.  mkdir backend frontend && cd backend

3.  python -m venv venv && source venv/bin/activate

4.  pip install fastapi uvicorn pydantic python-dotenv

5.  Create main.py with app = FastAPI(), CORS middleware, and GET
    /health returning {status: ok}

6.  Create config.py using pydantic-settings BaseSettings reading from
    .env

7.  Verify: uvicorn main:app \--reload responds at localhost:8000/docs

**Phase 2 --- Google OAuth**

8.  pip install google-auth google-auth-oauthlib
    google-api-python-client python-jose

9.  Create Google Cloud project, enable Calendar API, create OAuth2
    credentials

10. Implement GET /auth/google --- generates authorization URL with
    calendar scope

11. Implement GET /auth/callback --- exchanges code for tokens, creates
    JWT, redirects

12. Implement get_current_user() FastAPI dependency that validates JWT

13. Test with browser: hit /auth/google, complete Google flow, verify
    /auth/me returns user

**Phase 3 --- Calendar Service**

14. Create services/calendar_service.py

15. Implement list_events(creds, start_date, end_date) --- calls
    events.list()

16. Implement create_event(creds, event_dict) --- calls events.insert()

17. Implement update_event(creds, event_id, updates) --- calls
    events.patch()

18. Implement delete_event(creds, event_id) --- calls events.delete()

19. Wire into GET /calendar/events and test via Swagger UI

**Phase 4 --- LLM + Function Calling**

20. pip install openai

21. Create function_definitions/calendar_functions.py with all 6 schemas
    from Section 5

22. Create services/llm_service.py --- async wrapper around
    openai.chat.completions.create

23. Create services/session_service.py --- in-memory dict {session_id:
    \[messages\]}

24. Implement POST /chat following the handler logic in Section 4.4

25. Test: POST /chat with \'What is on my calendar today?\' --- should
    see list_events called

**Phase 5 --- Conflict Engine**

26. Create services/conflict_service.py

27. Implement check_conflict(new_start, new_end, existing_events) using
    interval overlap logic

28. Implement find_free_slots(creds, date, duration_minutes,
    working_hours) --- fetches events, finds gaps

29. Add check_conflicts as a calendar function the LLM can call

30. Test: ask to create event that overlaps existing --- LLM should NOT
    create and instead suggest slots

**Phase 6 --- React Frontend**

31. npm create vite@latest frontend \-- \--template react-ts

32. npm install tailwindcss \@tanstack/react-query axios date-fns
    react-router-dom framer-motion lucide-react react-markdown

33. Configure Tailwind dark theme with custom color tokens from Section
    3.5

34. Create api/client.ts, api/chat.ts, api/calendar.ts

35. Create routing in App.tsx: /, /auth/callback, /chat

36. Implement LandingPage with hero section and \'Connect Google
    Calendar\' button

37. Implement OAuthCallback --- reads ?token= from URL, stores in
    localStorage, redirects to /chat

**Phase 7 --- Chat UI**

38. Create ChatPanel with useState for messages array

39. Create UserMessage and AssistantMessage components (AssistantMessage
    renders markdown)

40. Create TypingIndicator --- 3-dot animated loading (CSS animation)

41. Create ToolCallIndicator --- collapsed pill showing function name;
    expands on click to show JSON

42. Create InputBar with textarea (Enter to send, Shift+Enter for
    newline)

43. Wire sendMessage() using React Query mutation --- optimistic update
    adds user message instantly

**Phase 8 --- Calendar Sidebar**

44. Create MiniMonthView --- pure CSS grid of 7 columns, 5-6 rows, today
    highlighted blue

45. Create DayEventList --- shows events for selected day, fetched via
    React Query

46. After each successful /chat call that returns events_affected,
    invalidate calendar query to refresh sidebar

47. Make sidebar collapsible on mobile (toggle button in header)

**Phase 9 --- Polish**

48. Apply dark theme consistently --- bg-slate-900 base, bg-slate-800
    surfaces

49. Add framer-motion fade-in on each new message (AnimatePresence +
    motion.div)

50. Add loading skeleton for calendar sidebar while fetching

51. Add error toast component for API failures

52. Make InputBar sticky at bottom; MessageList scrolls independently

53. Test on mobile viewport --- sidebar should stack below chat on small
    screens

**11. Demo Script (Portfolio & Interviews)**

**11.1 Demo Recording Checklist**

+-----------------------------------------------------------------------+
| Record a 2-3 minute Loom/screen recording. Show these 4 scenarios in  |
| sequence.                                                             |
|                                                                       |
| Keep the ToolCallIndicator visible so viewers can see the function    |
| being called.                                                         |
|                                                                       |
| This is what makes the project stand out from \'just another          |
| chatbot\'.                                                            |
+-----------------------------------------------------------------------+

**11.2 The 4 Demo Queries**

**Demo 1 --- List Events (Simple)**

+-----------------------------------------------------------------------+
| USER: \'What do I have on my calendar today?\'                        |
|                                                                       |
| SHOW: list_events function call indicator visible                     |
|                                                                       |
| Clean bulleted list of today\'s events in the response                |
|                                                                       |
| Calendar sidebar updating to highlight today\'s events                |
+-----------------------------------------------------------------------+

**Demo 2 --- Create Event (Happy Path)**

+-----------------------------------------------------------------------+
| USER: \'Schedule a team standup tomorrow at 10am for 30 minutes\'     |
|                                                                       |
| SHOW: check_conflicts called -\> no conflict                          |
|                                                                       |
| create_event called with correct args                                 |
|                                                                       |
| Calendar sidebar refreshes and new event appears                      |
|                                                                       |
| Assistant confirms with timezone                                      |
+-----------------------------------------------------------------------+

**Demo 3 --- Conflict Detection (Killer Feature)**

+-----------------------------------------------------------------------+
| USER: \'Book a call with Rahul tomorrow at 10am for 1 hour\'          |
|                                                                       |
| (where a pre-existing event exists at 10am)                           |
|                                                                       |
| SHOW: check_conflicts called -\> conflict returned                    |
|                                                                       |
| NO create_event called (prove the LLM respected the rule)             |
|                                                                       |
| 3 alternative slots suggested                                         |
|                                                                       |
| USER: \'The first slot works\'                                        |
|                                                                       |
| SHOW: create_event called at the suggested time                       |
|                                                                       |
| Event confirmed in sidebar                                            |
+-----------------------------------------------------------------------+

**Demo 4 --- Reschedule (Multi-function Chain)**

+-----------------------------------------------------------------------+
| USER: \'Move my evening meeting today to Friday at the same time\'    |
|                                                                       |
| SHOW: list_events called to find event_id                             |
|                                                                       |
| check_conflicts called for Friday                                     |
|                                                                       |
| update_event called                                                   |
|                                                                       |
| Old event disappears from sidebar, new one appears on Friday          |
+-----------------------------------------------------------------------+

**11.3 Interview Talking Points**

  -------------------------- --------------------------------------------
  **Question**               **Your Answer**

  Why function calling and   Function calling gives deterministic JSON
  not LangChain agents?      output. I can write unit tests against it.
                             LangChain ReAct agents can hallucinate tool
                             inputs. For production calendar operations,
                             determinism matters more than flexibility.

  How does conflict          I do NOT let the LLM detect conflicts --- it
  detection work?            would hallucinate. The LLM calls
                             check_conflicts(), which is a Python
                             function that fetches real events from
                             Google Calendar and runs a simple interval
                             overlap check. The result is returned to the
                             LLM as a tool result, and the LLM then
                             reasons about alternatives.

  How do you handle timezone Every request includes the user\'s IANA
  issues?                    timezone. The backend converts all times to
                             UTC before storing and comparing, then
                             converts back to local timezone for display.
                             The LLM always receives and outputs times in
                             the user\'s local timezone.

  How would you scale this?  Replace in-memory session store with Redis.
                             Add a user database (PostgreSQL) for storing
                             Google tokens. Rate limit the /chat endpoint
                             per user. Add a queue for calendar
                             operations to handle concurrent requests.

  What\'s the biggest bug    The LLM was creating events without checking
  you fixed?                 conflicts first when I phrased the system
                             prompt weakly. I fixed it by adding an
                             explicit rule: \'ALWAYS call check_conflicts
                             before create_event\' and by making
                             check_conflicts a required first step in the
                             function chain via backend validation.
  -------------------------- --------------------------------------------

**12. Deployment & DevOps**

**12.1 Docker Compose**

+-----------------------------------------------------------------------+
| \# docker-compose.yml                                                 |
|                                                                       |
| version: \'3.9\'                                                      |
|                                                                       |
| services:                                                             |
|                                                                       |
| backend:                                                              |
|                                                                       |
| build: ./backend                                                      |
|                                                                       |
| ports: \[\'8000:8000\'\]                                              |
|                                                                       |
| env_file: .env                                                        |
|                                                                       |
| volumes: \[\'./backend:/app\'\]                                       |
|                                                                       |
| frontend:                                                             |
|                                                                       |
| build: ./frontend                                                     |
|                                                                       |
| ports: \[\'5173:5173\'\]                                              |
|                                                                       |
| environment:                                                          |
|                                                                       |
| \- VITE_API_URL=http://localhost:8000                                 |
|                                                                       |
| depends_on: \[backend\]                                               |
|                                                                       |
| redis: \# optional, for production sessions                           |
|                                                                       |
| image: redis:7-alpine                                                 |
|                                                                       |
| ports: \[\'6379:6379\'\]                                              |
+-----------------------------------------------------------------------+

**12.2 Free Hosting Options**

  ---------------- --------------------- ---------------------------------
  **Service**      **What to host**      **Free tier**

  Render.com       FastAPI backend       750 hours/month, auto-deploy from
                                         GitHub

  Vercel           React frontend        Unlimited, CDN, custom domain

  Railway          Backend + Redis       \$5 credit/month, very easy setup

  Fly.io           Full stack via Docker 3 shared VMs free
  ---------------- --------------------- ---------------------------------

**12.3 README Must-Haves**

-   Live demo link (Vercel frontend URL)

-   Architecture diagram (can be a simple ASCII diagram or image)

-   Tech stack badges (shields.io)

-   Quick start: git clone, .env setup, docker compose up

-   Feature list with screenshots

-   Link to demo video (Loom / YouTube)

-   API documentation link (FastAPI /docs auto-generates this)

-   Known limitations and future scope section

**13. Testing Plan**

**13.1 Unit Tests (Backend)**

  -------------------------- ---------------------------- --------------------
  **Test File**              **Tests**                    **Coverage Target**

  test_conflict.py           check_conflict() with: no    100%
                             conflicts, full overlap,     
                             partial overlap, adjacent    
                             events                       

  test_free_slot.py          find_free_slots() with:      100%
                             empty day, fully booked day, 
                             slots near working hours     

  test_datetime_utils.py     parse_natural_date() for:    95%
                             \'tomorrow\', \'next         
                             Monday\', \'in 2 hours\'     

  test_calendar_service.py   Mocked Google API responses  90%
                             for                          
                             list/create/update/delete    

  test_chat.py               POST /chat with mocked       85%
                             OpenAI and Calendar APIs --- 
                             all 6 function paths         
  -------------------------- ---------------------------- --------------------

**13.2 E2E Test Scenarios**

  ------------------------------ ----------------------------------------
  **Scenario**                   **Expected Behaviour**

  Create event --- no conflict   Event created; response confirms title,
                                 date, time, timezone

  Create event --- conflict      No event created; response lists
  exists                         conflict and 3 alternatives

  List events --- empty calendar Friendly message: \'You have no events
                                 on \[date\]\'

  Update event --- event not     LLM calls list_events first; then
  found                          updates with correct event_id

  Delete event --- asks          LLM asks \'Are you sure?\' on first
  confirmation                   delete request

  Delete event --- confirmed     Event deleted; calendar sidebar updates

  Timezone query: \'tomorrow at  Event stored in UTC; displayed as 9am
  9am IST\'                      IST to user

  Ambiguous time: \'this         LLM picks 14:00 and mentions it; user
  afternoon\'                    can correct
  ------------------------------ ----------------------------------------

**14. Risks & Mitigations**

  ------------------ ---------------- ------------ ----------------------------------
  **Risk**           **Likelihood**   **Impact**   **Mitigation**

  LLM skips conflict Medium           High         Backend validates: if create_event
  check                                            is called without a prior
                                                   check_conflicts in the same turn,
                                                   run it automatically before
                                                   proceeding

  Google OAuth2      High             Medium       Implement auto-refresh in
  token expiry                                     get_valid_google_credentials();
                                                   wrap all calendar calls in
                                                   try/except for auth errors

  OpenAI API cost    Low              Medium       Use gpt-3.5-turbo for development;
  overrun                                          switch to gpt-4o only for demo.
                                                   Add per-session token counter with
                                                   soft limit

  Wrong event_id on  Medium           High         Always call list_events first
  update/delete                                    (enforced in system prompt +
                                                   backend validation before
                                                   executing update/delete)

  Timezone parsing   Medium           Medium       Use pytz/dateutil for all
  errors                                           conversions; never use naive
                                                   datetime objects in the codebase

  Google Calendar    Low              Low          Cache list_events for 30 seconds
  API rate limit (1M                               per user; use ETags for
  requests/day)                                    conditional requests
  ------------------ ---------------- ------------ ----------------------------------

**15. Future Scope**

**Phase 2 Features**

-   Email integration --- auto-send Google Meet invite to attendees

-   Multi-calendar support --- switch between personal and work
    calendars

-   Recurring event intelligence --- \'Cancel all my standups next
    week\'

-   Smart scheduling --- \'Schedule 3 focus blocks of 2 hours each this
    week avoiding meetings\'

-   Calendar analytics --- \'How many hours did I spend in meetings last
    week?\'

-   Slack/Teams notification --- send message when event is created or
    updated

**Production Hardening**

-   PostgreSQL --- store users, sessions, and audit log of all calendar
    operations

-   Rate limiting --- per-user throttle on /chat (e.g. 30 requests/min)

-   LangSmith tracing --- observe every LLM call and tool invocation

-   Structured logging --- JSON logs with user_id, session_id, latency,
    tokens used

-   Staging environment --- separate Google OAuth app for dev/prod

AI Calendar Assistant \| PRD v1.0 \| Implementation Ready \| \[Your
Name\]

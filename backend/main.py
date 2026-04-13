"""FastAPI application — AI Calendar Assistant Backend.

Main entry point with CORS, router registration, and health check.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from routers import auth, chat, calendar

# Create FastAPI app
app = FastAPI(
    title="AI Calendar Assistant",
    description="Agentic scheduling chatbot powered by Groq LLM + Google Calendar API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(calendar.router, prefix="/api")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "AI Calendar Assistant",
        "demo_mode": settings.demo_mode,
        "llm_model": settings.llm_model,
    }


@app.get("/")
async def root():
    """Root redirect to docs."""
    return {
        "message": "AI Calendar Assistant API",
        "docs": "/docs",
        "health": "/health",
    }

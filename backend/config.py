"""Application configuration using Pydantic Settings."""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Groq LLM (OpenAI-compatible)
    groq_api_key: str = ""
    llm_model: str = "llama-3.1-70b-versatile"
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_max_tokens: int = 1024

    # Google OAuth2
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/callback"
    google_scopes: str = "https://www.googleapis.com/auth/calendar https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile"

    # JWT
    jwt_secret: str = "change-me-to-a-random-256bit-secret"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 10080  # 7 days

    # App
    frontend_url: str = "http://localhost:5173"
    allowed_origins: str = "http://localhost:5173,http://localhost:3000"
    max_context_messages: int = 20

    # Demo mode
    demo_mode: bool = True

    @property
    def google_scopes_list(self) -> List[str]:
        return self.google_scopes.split()

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# FIX 8: Enforce strong JWT secret at startup
if settings.jwt_secret == "change-me-to-a-random-256bit-secret" or len(settings.jwt_secret) < 32:
    raise RuntimeError(
        "SECURITY ERROR: JWT_SECRET is the insecure default or too short (< 32 chars). "
        "Set a strong, random JWT_SECRET in your .env file. "
        "Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\""
    )

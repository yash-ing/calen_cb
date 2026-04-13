"""FastAPI dependencies for authentication and Google credentials."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Any, Optional

from config import settings
from utils.token_utils import decode_jwt, get_refreshed_credentials, DEMO_USER

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Dict[str, Any]:
    """Validate JWT and return current user info."""
    # Demo mode: return demo user if no token or demo mode enabled
    if settings.demo_mode:
        if credentials is None:
            return DEMO_USER
        # Still try to decode if token provided
        payload = decode_jwt(credentials.credentials)
        if payload:
            return {
                "user_id": payload["sub"],
                "email": payload.get("email", ""),
                "name": payload.get("name", ""),
            }
        return DEMO_USER

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_jwt(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "user_id": payload["sub"],
        "email": payload.get("email", ""),
        "name": payload.get("name", ""),
    }


async def get_google_creds(user: Dict[str, Any] = Depends(get_current_user)):
    """Get valid Google credentials for the current user.
    Auto-refreshes expired tokens via get_refreshed_credentials (FIX 1).
    """
    if settings.demo_mode:
        return None  # Calendar service handles demo mode internally

    creds = get_refreshed_credentials(user["user_id"])
    if creds is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google Calendar not connected. Please authenticate first.",
        )

    return creds

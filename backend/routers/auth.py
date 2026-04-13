"""Auth router — Google OAuth2 flow + JWT session management."""

import logging
from typing import Dict, Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from config import settings
from dependencies import get_current_user
from utils.token_utils import (
    create_jwt, store_google_tokens, remove_google_tokens,
    get_demo_jwt, DEMO_USER
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/google")
async def google_auth():
    """Redirect to Google OAuth consent screen.
    In demo mode, returns a demo JWT directly.
    """
    if settings.demo_mode:
        token = get_demo_jwt()
        redirect_url = f"{settings.frontend_url}/auth/callback?token={token}"
        return RedirectResponse(url=redirect_url)

    # Build the Google authorization URL manually — no oauthlib needed
    import urllib.parse
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": " ".join(settings.google_scopes_list),
        "access_type": "offline",
        "prompt": "consent",
    }
    authorization_url = (
        "https://accounts.google.com/o/oauth2/auth?"
        + urllib.parse.urlencode(params)
    )
    return RedirectResponse(url=authorization_url)


@router.get("/callback")
async def google_callback(request: Request):
    """Handle Google OAuth callback — exchange code for tokens."""

    # Demo-mode token passthrough
    token = request.query_params.get("token")
    if token:
        return RedirectResponse(
            url=f"{settings.frontend_url}/auth/callback?token={token}"
        )

    if settings.demo_mode:
        jwt_token = get_demo_jwt()
        return RedirectResponse(
            url=f"{settings.frontend_url}/auth/callback?token={jwt_token}"
        )

    code = request.query_params.get("code")
    error = request.query_params.get("error")

    if error:
        logger.error(f"Google OAuth error: {error}")
        raise HTTPException(status_code=400, detail=f"Google OAuth error: {error}")

    if not code:
        raise HTTPException(status_code=400, detail="No authorization code provided")

    try:
        # --- Step 1: Exchange code for tokens via httpx (no oauthlib) ---
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": settings.google_redirect_uri,
                    "grant_type": "authorization_code",
                },
            )

        token_data = token_response.json()
        logger.info(f"Token exchange status: {token_response.status_code}")

        if "error" in token_data:
            logger.error(f"Token exchange error: {token_data}")
            raise HTTPException(
                status_code=400,
                detail=f"Token exchange failed: {token_data.get('error_description', token_data['error'])}"
            )

        access_token = token_data["access_token"]
        refresh_token = token_data.get("refresh_token")

        # --- Step 2: Fetch user info ---
        async with httpx.AsyncClient() as client:
            user_response = await client.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )

        user_info = user_response.json()
        logger.info(f"User info fetched for: {user_info.get('email', 'unknown')}")

        user_id = user_info.get("id", "")
        email = user_info.get("email", "")
        name = user_info.get("name", "")

        if not user_id or not email:
            raise HTTPException(status_code=400, detail="Failed to retrieve user info from Google")

        # --- Step 3: Store tokens & issue JWT ---
        store_google_tokens(user_id, {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "email": email,
            "name": name,
        })

        jwt_token = create_jwt(user_id, email, name)

        return RedirectResponse(
            url=f"{settings.frontend_url}/auth/callback?token={jwt_token}"
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        logger.error(f"OAuth callback unexpected error: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@router.get("/me")
async def get_me(user: Dict[str, Any] = Depends(get_current_user)):
    """Return current user profile."""
    return {
        "user_id": user["user_id"],
        "email": user["email"],
        "name": user["name"],
        "is_demo": settings.demo_mode,
    }


@router.post("/logout")
async def logout(user: Dict[str, Any] = Depends(get_current_user)):
    """Clear session and Google tokens."""
    remove_google_tokens(user["user_id"])
    return {"message": "Logged out successfully"}


@router.get("/demo-token")
async def get_demo_token():
    """Get a demo JWT token (for development convenience)."""
    if not settings.demo_mode:
        raise HTTPException(status_code=403, detail="Demo mode is disabled")
    token = get_demo_jwt()
    return {"token": token, "user": DEMO_USER}

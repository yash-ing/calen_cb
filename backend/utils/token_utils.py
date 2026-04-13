"""JWT and Google OAuth token management utilities.

Token store is persisted to disk (tokens.json next to main.py) so that
Google tokens survive uvicorn --reload restarts.  Optionally encrypted
at rest via TOKENS_ENCRYPTION_KEY env var (Fernet / cryptography).
"""

import json
import logging
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional, Dict, Any

from jose import jwt, JWTError
from config import settings

logger = logging.getLogger(__name__)

# ── Disk-backed token store ──────────────────────────────────────────────────
# Stored at backend/tokens.json  (next to main.py)
_TOKENS_FILE = Path(__file__).parent.parent / "tokens.json"

# ── Optional Fernet encryption (FIX 9) ───────────────────────────────────────
_FERNET = None
_ENCRYPTION_KEY = os.environ.get("TOKENS_ENCRYPTION_KEY", "")

if _ENCRYPTION_KEY:
    try:
        from cryptography.fernet import Fernet
        # Accept 32-byte hex → convert to 32-byte base64-urlsafe key
        if len(_ENCRYPTION_KEY) == 64:
            import base64
            _FERNET = Fernet(base64.urlsafe_b64encode(bytes.fromhex(_ENCRYPTION_KEY)))
        else:
            # Assume already base64-urlsafe
            _FERNET = Fernet(_ENCRYPTION_KEY.encode())
        logger.info("Token store encryption ENABLED")
    except Exception as e:
        logger.warning(f"TOKENS_ENCRYPTION_KEY provided but unusable ({e}); falling back to plaintext")
else:
    logger.warning(
        "TOKENS_ENCRYPTION_KEY not set — tokens.json is stored in plaintext. "
        "Set a 32-byte hex key in your .env for production."
    )


def _load_store() -> Dict[str, Any]:
    """Load the token store from disk, return empty dict on any error."""
    try:
        if not _TOKENS_FILE.exists():
            return {}
        raw = _TOKENS_FILE.read_bytes()
        if _FERNET:
            raw = _FERNET.decrypt(raw)
        return json.loads(raw.decode("utf-8"))
    except Exception:
        return {}


def _save_store(store: Dict[str, Any]) -> None:
    """Persist the token store to disk (optionally encrypted)."""
    try:
        raw = json.dumps(store, indent=2, default=str).encode("utf-8")
        if _FERNET:
            raw = _FERNET.encrypt(raw)
        _TOKENS_FILE.write_bytes(raw)
    except Exception as e:
        logger.warning(f"Could not save token store: {e}")


# ── Demo mode user ────────────────────────────────────────────────────────────
DEMO_USER = {
    "user_id": "demo-user-001",
    "email": "demo@calendarai.dev",
    "name": "Demo User",
    "picture": "",
}


# ── JWT helpers ───────────────────────────────────────────────────────────────
def create_jwt(user_id: str, email: str, name: str = "") -> str:
    """Create a JWT token for a user session."""
    payload = {
        "sub": user_id,
        "email": email,
        "name": name,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_jwt(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        return payload
    except JWTError:
        return None


# ── Token store (disk-backed) ─────────────────────────────────────────────────
def store_google_tokens(user_id: str, tokens: Dict[str, Any]) -> None:
    """Persist Google OAuth tokens for a user to disk."""
    store = _load_store()
    store[user_id] = tokens
    _save_store(store)


def get_google_tokens(user_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve stored Google tokens for a user from disk."""
    return _load_store().get(user_id)


def remove_google_tokens(user_id: str) -> None:
    """Remove Google tokens for a user (logout)."""
    store = _load_store()
    store.pop(user_id, None)
    _save_store(store)


def get_demo_jwt() -> str:
    """Create a JWT for the demo user."""
    return create_jwt(
        user_id=DEMO_USER["user_id"],
        email=DEMO_USER["email"],
        name=DEMO_USER["name"],
    )


# ── Auto-refresh credentials (FIX 1) ─────────────────────────────────────────
def get_refreshed_credentials(user_id: str):
    """Load tokens, build a google.oauth2.credentials.Credentials object,
    auto-refresh if expired, persist updated tokens, and return the Credentials.

    Returns None if no tokens exist for the user.
    """
    tokens = get_google_tokens(user_id)
    if tokens is None:
        return None

    from google.oauth2.credentials import Credentials
    import google.auth.transport.requests

    creds = Credentials(
        token=tokens.get("access_token"),
        refresh_token=tokens.get("refresh_token"),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        scopes=settings.google_scopes_list,
    )

    # If expired (or about to expire), refresh using the refresh_token
    if creds.expired or not creds.valid:
        try:
            creds.refresh(google.auth.transport.requests.Request())
            # Persist the refreshed access_token + new expiry back to disk
            tokens["access_token"] = creds.token
            tokens["expiry"] = creds.expiry.isoformat() if creds.expiry else None
            store_google_tokens(user_id, tokens)
            logger.info(f"Refreshed Google tokens for user {user_id}")
        except Exception as e:
            logger.error(f"Failed to refresh Google tokens for user {user_id}: {e}")
            # Return stale creds and let the caller deal with the 401
            pass

    return creds

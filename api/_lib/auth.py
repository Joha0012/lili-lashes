"""Stateless HMAC-SHA256 session authentication for Lili Lashes admin."""

import base64
import hashlib
import hmac
import json
import os
import time
from http.cookies import SimpleCookie
from typing import Optional

COOKIE_NAME = "lililashes_session"
SESSION_TTL_SECONDS = 7 * 24 * 60 * 60


def get_admin_credentials() -> tuple[str, str]:
    """Return configured (username, password) from environment variables."""
    user = os.environ.get("ADMIN_USER", "").strip()
    password = os.environ.get("ADMIN_PASSWORD", "")
    return user, password


def is_credentials_configured() -> bool:
    """Return True when both ADMIN_USER and ADMIN_PASSWORD are configured."""
    user, password = get_admin_credentials()
    return bool(user and password)


def is_using_default_credentials() -> bool:
    """Kept for API compatibility; returns True if SESSION_SECRET is unset."""
    return not os.environ.get("SESSION_SECRET", "").strip()


def _get_secret() -> bytes:
    secret = os.environ.get("SESSION_SECRET", "").strip()
    if not secret:
        user, password = get_admin_credentials()
        secret = f"lililashes-session-key::{user}::{password}"
    return secret.encode("utf-8")


def verify_credentials(username: str, password: str) -> bool:
    """Verify submitted credentials against env vars in constant time."""
    expected_user, expected_pass = get_admin_credentials()
    if not expected_user or not expected_pass:
        return False
    user_ok = hmac.compare_digest(username.strip().lower(), expected_user.lower())
    pass_ok = hmac.compare_digest(password, expected_pass)
    return user_ok and pass_ok


def create_session_token(username: str) -> str:
    """Create a signed session token valid for SESSION_TTL_SECONDS."""
    payload = {
        "u": username.strip(),
        "exp": int(time.time()) + SESSION_TTL_SECONDS,
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    b64_payload = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    sig = hmac.new(_get_secret(), b64_payload.encode("ascii"), hashlib.sha256).digest()
    b64_sig = base64.urlsafe_b64encode(sig).decode("ascii").rstrip("=")
    return f"{b64_payload}.{b64_sig}"


def verify_session_token(token: Optional[str]) -> Optional[dict]:
    """Verify and decode a signed session token, or return None."""
    if not token or "." not in token or not is_credentials_configured():
        return None
    parts = token.split(".", 1)
    if len(parts) != 2:
        return None
    b64_payload, b64_sig = parts
    expected_sig = hmac.new(
        _get_secret(), b64_payload.encode("ascii"), hashlib.sha256
    ).digest()
    expected_b64_sig = base64.urlsafe_b64encode(expected_sig).decode("ascii").rstrip("=")
    if not hmac.compare_digest(b64_sig, expected_b64_sig):
        return None
    try:
        padded = b64_payload + "=" * (-len(b64_payload) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    except Exception:
        return None
    if not isinstance(payload, dict):
        return None
    exp = payload.get("exp")
    if not isinstance(exp, int) or exp < int(time.time()):
        return None
    return payload


def extract_session_from_headers(headers) -> Optional[dict]:
    """Read Cookie header and validate session token if present."""
    cookie_header = headers.get("Cookie") if headers else None
    if not cookie_header:
        return None
    cookie = SimpleCookie()
    try:
        cookie.load(cookie_header)
    except Exception:
        return None
    morsel = cookie.get(COOKIE_NAME)
    if not morsel:
        return None
    return verify_session_token(morsel.value)


def build_session_cookie(token: str, is_https: bool) -> str:
    """Format Set-Cookie header string for an active session."""
    parts = [
        f"{COOKIE_NAME}={token}",
        "Path=/",
        f"Max-Age={SESSION_TTL_SECONDS}",
        "HttpOnly",
        "SameSite=Lax",
    ]
    if is_https:
        parts.append("Secure")
    return "; ".join(parts)


def build_clear_cookie(is_https: bool) -> str:
    """Format Set-Cookie header string that clears the session cookie."""
    parts = [
        f"{COOKIE_NAME}=",
        "Path=/",
        "Max-Age=0",
        "HttpOnly",
        "SameSite=Lax",
    ]
    if is_https:
        parts.append("Secure")
    return "; ".join(parts)

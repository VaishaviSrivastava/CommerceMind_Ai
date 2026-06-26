from __future__ import annotations

from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import Any, Callable, Mapping, TypeVar

from flask import Flask, g, jsonify, session

from config import get_settings
from database.database import SessionLocal
from database.models import User
from services.auth_service import AuthService, AuthorizationError


AUTH_SESSION_KEY = "commercemind_auth_session"
AUTH_USER_KEY = "commercemind_auth_user"
SESSION_COOKIE_NAME = "commercemind_session"
SESSION_TTL_SECONDS = 60 * 60 * 12
REMEMBER_ME_TTL_SECONDS = 60 * 60 * 24 * 30

RouteHandler = TypeVar("RouteHandler", bound=Callable[..., Any])


def init_auth(app: Flask) -> None:
    settings = get_settings()
    app.secret_key = settings.flask_secret_key.get_secret_value()
    app.config.setdefault("SESSION_COOKIE_NAME", SESSION_COOKIE_NAME)
    app.config.setdefault("SESSION_COOKIE_HTTPONLY", True)
    app.config.setdefault("SESSION_COOKIE_SAMESITE", "Lax")
    app.config.setdefault("SESSION_COOKIE_SECURE", settings.is_production)
    app.config.setdefault(
        "PERMANENT_SESSION_LIFETIME",
        timedelta(seconds=REMEMBER_ME_TTL_SECONDS),
    )


def store_auth_session(session_payload: Mapping[str, Any]) -> None:
    session[AUTH_SESSION_KEY] = dict(session_payload)
    session.permanent = bool(session_payload.get("remember_me"))


def clear_auth_session() -> None:
    session.pop(AUTH_SESSION_KEY, None)
    session.permanent = False
    if hasattr(g, AUTH_USER_KEY):
        delattr(g, AUTH_USER_KEY)


def get_auth_session() -> dict[str, Any] | None:
    session_payload = session.get(AUTH_SESSION_KEY)

    if not is_session_active(session_payload):
        clear_auth_session()
        return None

    return dict(session_payload)


def get_current_user() -> User:
    cached_user = getattr(g, AUTH_USER_KEY, None)
    if isinstance(cached_user, User) and cached_user.is_active:
        return cached_user

    session_payload = get_auth_session()
    if not session_payload:
        raise AuthorizationError(
            "Authentication required.",
            ["Authentication required."],
        )

    try:
        user_id = int(session_payload["user_id"])
    except (TypeError, ValueError):
        clear_auth_session()
        raise AuthorizationError(
            "Authentication required.",
            ["Authentication required."],
        ) from None

    with SessionLocal() as db:
        user = AuthService(db).get_user_by_id(user_id)

    if not user or not user.is_active:
        clear_auth_session()
        raise AuthorizationError(
            "Authentication required.",
            ["Authentication required."],
        )

    setattr(g, AUTH_USER_KEY, user)
    return user


def login_required(view_func: RouteHandler) -> RouteHandler:
    @wraps(view_func)
    def wrapped_view(*args: Any, **kwargs: Any):
        try:
            get_current_user()
        except AuthorizationError as exc:
            return jsonify({"message": exc.message, "errors": exc.messages}), 401

        return view_func(*args, **kwargs)

    return wrapped_view  # type: ignore[return-value]


def is_session_active(session_payload: Mapping[str, Any] | None) -> bool:
    if not isinstance(session_payload, Mapping):
        return False

    user_id = session_payload.get("user_id")
    issued_at = _parse_timestamp(session_payload.get("issued_at"))
    if not user_id or issued_at is None:
        return False

    ttl_seconds = REMEMBER_ME_TTL_SECONDS if session_payload.get("remember_me") else SESSION_TTL_SECONDS
    expires_at = issued_at + timedelta(seconds=ttl_seconds)
    return datetime.now(timezone.utc) < expires_at


def get_current_user_id() -> int | None:
    session_payload = get_auth_session()
    if not session_payload:
        return None

    try:
        return int(session_payload["user_id"])
    except (TypeError, ValueError):
        clear_auth_session()
        return None


def _parse_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None

    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None

    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)

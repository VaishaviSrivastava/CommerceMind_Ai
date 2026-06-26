from __future__ import annotations

from typing import Any, Mapping

from flask import Blueprint, jsonify, request

from database.database import SessionLocal
from services.auth_service import (
    AuthError,
    AuthService,
    AuthenticationError,
    AuthorizationError,
    DependencyError,
    ValidationError,
)
from utils.auth_middleware import clear_auth_session, get_current_user, login_required, store_auth_session


auth_blueprint = Blueprint("auth", __name__, url_prefix="/auth")


@auth_blueprint.post("/register")
def register():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            result = AuthService(db).register_user(
                email=str(payload.get("email", "")),
                password=str(payload.get("password", "")),
                confirm_password=_optional_string(payload.get("confirm_password")),
                full_name=_optional_string(payload.get("full_name")),
                remember_me=_as_bool(payload.get("remember_me", False)),
            )
        store_auth_session(result.session)
        return jsonify({"message": result.message, "user": result.user}), 201
    except Exception as exc:
        return _error_response(exc)


@auth_blueprint.post("/login")
def login():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            result = AuthService(db).authenticate_user(
                email=str(payload.get("email", "")),
                password=str(payload.get("password", "")),
                remember_me=_as_bool(payload.get("remember_me", False)),
            )
        store_auth_session(result.session)
        return jsonify({"message": result.message, "user": result.user}), 200
    except Exception as exc:
        return _error_response(exc)


@auth_blueprint.post("/logout")
def logout():
    clear_auth_session()
    return jsonify({"message": "Signed out successfully."}), 200


@auth_blueprint.get("/me")
@login_required
def me():
    try:
        user = get_current_user()
        with SessionLocal() as db:
            serialized_user = AuthService(db).serialize_user(user)
        return jsonify(
            {
                "message": "Authenticated user loaded successfully.",
                "user": serialized_user,
            }
        ), 200
    except Exception as exc:
        return _error_response(exc)


def _get_request_payload() -> Mapping[str, Any]:
    if request.is_json:
        payload = request.get_json(silent=True) or {}
        if isinstance(payload, Mapping):
            return payload

    if request.form:
        return request.form.to_dict(flat=True)

    return {}


def _optional_string(value: Any) -> str | None:
    if value is None:
        return None

    cleaned_value = str(value).strip()
    return cleaned_value or None


def _as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y", "on"}
    return False


def _error_response(error: Exception):
    if isinstance(error, ValidationError):
        return _json_error(error.message, error.messages, 400)

    if isinstance(error, AuthenticationError):
        return _json_error(error.message, error.messages, 401)

    if isinstance(error, AuthorizationError):
        return _json_error(error.message, error.messages, 403)

    if isinstance(error, DependencyError):
        return _json_error(error.message, error.messages, 503)

    if isinstance(error, RuntimeError):
        return _json_error(str(error), [str(error)], 500)

    if isinstance(error, AuthError):
        return _json_error(error.message, error.messages, 400)

    return _json_error(
        "An unexpected authentication error occurred.",
        ["An unexpected authentication error occurred."],
        500,
    )


def _json_error(message: str, errors: list[str], status_code: int):
    return jsonify({"message": message, "errors": errors}), status_code

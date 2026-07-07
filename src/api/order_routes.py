from __future__ import annotations

from typing import Any, Mapping

from flask import Blueprint, jsonify, request

from database.database import SessionLocal
from services.order_service import OrderService
from services.shopping_service import ShoppingActionError


order_blueprint = Blueprint(
    "orders",
    __name__,
    url_prefix="/orders",
)


@order_blueprint.post("/checkout")
def checkout():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            order = OrderService(db).create_order_from_cart(
                user_id=_required_positive_int(payload, "user_id"),
                cart_id=_optional_string(payload.get("cart_id")),
                session_id=_optional_string(payload.get("session_id")),
                currency=_optional_string(payload.get("currency")) or "INR",
                payment_method=_required_string(payload, "payment_method"),
                shipping_full_name=_required_string(payload, "shipping_full_name"),
                shipping_phone=_required_string(payload, "shipping_phone"),
                shipping_address_line=_required_string(payload, "shipping_address_line"),
                shipping_city=_required_string(payload, "shipping_city"),
                shipping_state=_required_string(payload, "shipping_state"),
                shipping_postal_code=_required_string(payload, "shipping_postal_code"),
                shipping_country=_required_string(payload, "shipping_country"),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify(
        {
            "message": "Order created successfully.",
            "order": order,
        }
    ), 201


@order_blueprint.post("/buy-now")
def buy_now():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            order = OrderService(db).create_order_for_product(
                user_id=_required_positive_int(payload, "user_id"),
                product_id=_required_positive_int(payload, "product_id"),
                quantity=_required_positive_int(payload, "quantity"),
                session_id=_optional_string(payload.get("session_id")),
                currency=_optional_string(payload.get("currency")) or "INR",
                payment_method=_required_string(payload, "payment_method"),
                shipping_full_name=_required_string(payload, "shipping_full_name"),
                shipping_phone=_required_string(payload, "shipping_phone"),
                shipping_address_line=_required_string(payload, "shipping_address_line"),
                shipping_city=_required_string(payload, "shipping_city"),
                shipping_state=_required_string(payload, "shipping_state"),
                shipping_postal_code=_required_string(payload, "shipping_postal_code"),
                shipping_country=_required_string(payload, "shipping_country"),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify(
        {
            "message": "Order placed successfully.",
            "order": order,
        }
    ), 201


@order_blueprint.get("/<int:user_id>")
def order_history(user_id: int):
    try:
        with SessionLocal() as db:
            orders = OrderService(db).get_order_history(user_id=user_id)
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code

    return jsonify(
        {
            "message": "Orders loaded successfully.",
            "orders": orders,
            "count": len(orders),
        }
    )


def _get_request_payload() -> Mapping[str, Any]:
    if not request.is_json:
        return {}

    payload = request.get_json(silent=True) or {}
    if isinstance(payload, Mapping):
        return payload

    return {}


def _required_positive_int(payload: Mapping[str, Any], field_name: str) -> int:
    value = payload.get(field_name)
    try:
        parsed_value = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a positive integer.") from None

    if parsed_value <= 0:
        raise ValueError(f"{field_name} must be a positive integer.")

    return parsed_value


def _optional_string(value: Any) -> str | None:
    if value is None:
        return None

    cleaned_value = str(value).strip()
    return cleaned_value or None


def _required_string(payload: Mapping[str, Any], field_name: str) -> str:
    cleaned_value = _optional_string(payload.get(field_name))
    if cleaned_value is None:
        raise ValueError(f"{field_name} is required.")
    return cleaned_value

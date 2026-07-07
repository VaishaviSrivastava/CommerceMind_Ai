from __future__ import annotations

from collections.abc import Mapping
from uuid import uuid4

import requests
import streamlit as st

from utils.auth_middleware import AUTH_SESSION_KEY, is_session_active


PRODUCTS_API_URL = "http://127.0.0.1:8000/products"
ORDERS_API_URL = "http://127.0.0.1:8000/orders"
STREAMLIT_SESSION_ID = "streamlit"
CART_SESSION_KEY = "commercemind_active_cart_id"
SHOPPING_FEEDBACK_KEY = "commercemind_shopping_feedback"


def add_product_to_wishlist(product_id: int) -> tuple[bool, str]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first."

    try:
        response = requests.post(
            f"{PRODUCTS_API_URL}/wishlist",
            json={
                "user_id": int(session["user_id"]),
                "product_id": product_id,
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return False, f"Could not update wishlist: {exc}"

    return _parse_response(response)


def add_product_to_cart(product_id: int, quantity: int = 1) -> tuple[bool, str]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first."

    user_id = int(session["user_id"])
    cart_id = _get_active_cart_id(user_id)

    try:
        response = requests.post(
            f"{PRODUCTS_API_URL}/cart",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "quantity": quantity,
                "cart_id": cart_id,
                "session_id": STREAMLIT_SESSION_ID,
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return False, f"Could not add product to cart: {exc}"

    return _parse_response(response)


def get_wishlist_state() -> tuple[bool, str, dict[str, object]]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first.", {"items": [], "count": 0}

    user_id = int(session["user_id"])
    return _get_shopping_state(f"{PRODUCTS_API_URL}/wishlist/{user_id}")


def get_cart_state() -> tuple[bool, str, dict[str, object]]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first.", {
            "items": [],
            "summary": {
                "unique_items": 0,
                "total_quantity": 0,
                "total_amount": 0.0,
            },
        }

    user_id = int(session["user_id"])
    cart_id = _peek_active_cart_id()
    params: dict[str, object] | None = None
    if cart_id:
        params = {
            "cart_id": cart_id,
            "session_id": STREAMLIT_SESSION_ID,
        }
    return _get_shopping_state(
        f"{PRODUCTS_API_URL}/cart/{user_id}",
        params=params,
    )


def remove_product_from_wishlist(product_id: int) -> tuple[bool, str]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first."

    try:
        response = requests.post(
            f"{PRODUCTS_API_URL}/wishlist/remove",
            json={
                "user_id": int(session["user_id"]),
                "product_id": product_id,
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return False, f"Could not update wishlist: {exc}"

    return _parse_response(response)


def update_cart_product_quantity(product_id: int, quantity: int) -> tuple[bool, str]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first."

    user_id = int(session["user_id"])
    cart_id = _get_active_cart_id(user_id)

    try:
        response = requests.post(
            f"{PRODUCTS_API_URL}/cart/update",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "quantity": quantity,
                "cart_id": cart_id,
                "session_id": STREAMLIT_SESSION_ID,
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return False, f"Could not update cart quantity: {exc}"

    return _parse_response(response)


def remove_product_from_cart(product_id: int) -> tuple[bool, str]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first."

    user_id = int(session["user_id"])
    cart_id = _get_active_cart_id(user_id)

    try:
        response = requests.post(
            f"{PRODUCTS_API_URL}/cart/remove",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "cart_id": cart_id,
                "session_id": STREAMLIT_SESSION_ID,
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return False, f"Could not update cart: {exc}"

    return _parse_response(response)


def checkout_cart(
    *,
    payment_method: str,
    shipping_full_name: str,
    shipping_phone: str,
    shipping_address_line: str,
    shipping_city: str,
    shipping_state: str,
    shipping_postal_code: str,
    shipping_country: str,
) -> tuple[bool, str, dict[str, object]]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first.", {}

    user_id = int(session["user_id"])
    cart_id = _get_active_cart_id(user_id)

    try:
        response = requests.post(
            f"{ORDERS_API_URL}/checkout",
            json=_build_checkout_payload(
                user_id=user_id,
                payment_method=payment_method,
                shipping_full_name=shipping_full_name,
                shipping_phone=shipping_phone,
                shipping_address_line=shipping_address_line,
                shipping_city=shipping_city,
                shipping_state=shipping_state,
                shipping_postal_code=shipping_postal_code,
                shipping_country=shipping_country,
                cart_id=cart_id,
            ),
            timeout=10,
        )
    except requests.RequestException as exc:
        return False, f"Could not complete checkout: {exc}", {}

    succeeded, message, payload = _parse_response_payload(response)
    if succeeded:
        st.session_state.pop(CART_SESSION_KEY, None)
    return succeeded, message, payload


def buy_product_now(
    product_id: int,
    *,
    quantity: int,
    payment_method: str,
    shipping_full_name: str,
    shipping_phone: str,
    shipping_address_line: str,
    shipping_city: str,
    shipping_state: str,
    shipping_postal_code: str,
    shipping_country: str,
) -> tuple[bool, str, dict[str, object]]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first.", {}

    user_id = int(session["user_id"])

    try:
        response = requests.post(
            f"{ORDERS_API_URL}/buy-now",
            json={
                **_build_checkout_payload(
                    user_id=user_id,
                    payment_method=payment_method,
                    shipping_full_name=shipping_full_name,
                    shipping_phone=shipping_phone,
                    shipping_address_line=shipping_address_line,
                    shipping_city=shipping_city,
                    shipping_state=shipping_state,
                    shipping_postal_code=shipping_postal_code,
                    shipping_country=shipping_country,
                ),
                "product_id": product_id,
                "quantity": quantity,
            },
            timeout=10,
        )
        print(response)
    except requests.RequestException as exc:
        return False, f"Could not place the order: {exc}", {}

    return _parse_response_payload(response)


def get_order_history_state() -> tuple[bool, str, dict[str, object]]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first.", {"orders": [], "count": 0}

    user_id = int(session["user_id"])
    return _get_state(f"{ORDERS_API_URL}/{user_id}")


def get_product_reviews(product_id: int) -> tuple[bool, str, dict[str, object]]:
    return _get_state(f"{PRODUCTS_API_URL}/{product_id}/reviews")


def submit_product_review(
    product_id: int,
    *,
    rating: int,
    review_title: str | None = None,
    review_text: str | None = None,
) -> tuple[bool, str, dict[str, object]]:
    session = _get_authenticated_session()
    if session is None:
        return False, "Please login first.", {}

    try:
        response = requests.post(
            f"{PRODUCTS_API_URL}/{product_id}/reviews",
            json={
                "user_id": int(session["user_id"]),
                "rating": rating,
                "review_title": review_title,
                "review_text": review_text,
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return False, f"Could not submit review: {exc}", {}

    return _parse_response_payload(response)


def store_shopping_feedback(*, success: bool, message: str) -> None:
    st.session_state[SHOPPING_FEEDBACK_KEY] = {
        "success": success,
        "message": message,
    }


def pop_shopping_feedback() -> dict[str, object] | None:
    feedback = st.session_state.pop(SHOPPING_FEEDBACK_KEY, None)
    if isinstance(feedback, dict):
        return feedback
    return None


def format_order_feedback_message(
    message: str,
    payload: Mapping[str, object] | None = None,
) -> str:
    order_payload: Mapping[str, object] = {}
    if isinstance(payload, Mapping):
        raw_order_payload = payload.get("order")
        if isinstance(raw_order_payload, Mapping):
            order_payload = raw_order_payload

    order_number = str(order_payload.get("order_number") or "").strip()
    order_status = str(order_payload.get("status") or "").strip()
    formatted_order_status = order_status.replace("_", " ").title() if order_status else ""

    detail_parts: list[str] = []
    if order_number:
        detail_parts.append(f"Order number: {order_number}.")
    if formatted_order_status:
        detail_parts.append(f"Status: {formatted_order_status}.")

    if not detail_parts:
        return message
    return f"{message} {' '.join(detail_parts)}"


def _get_authenticated_session() -> dict[str, object] | None:
    session_payload = st.session_state.get(AUTH_SESSION_KEY)
    if not is_session_active(session_payload):
        return None
    return dict(session_payload)


def _get_active_cart_id(user_id: int) -> str:
    existing_cart_id = _peek_active_cart_id()
    if existing_cart_id:
        return existing_cart_id

    cart_id = f"streamlit-cart-{user_id}-{uuid4().hex[:12]}"
    st.session_state[CART_SESSION_KEY] = cart_id
    return cart_id


def _peek_active_cart_id() -> str | None:
    existing_cart_id = st.session_state.get(CART_SESSION_KEY)
    if isinstance(existing_cart_id, str) and existing_cart_id:
        return existing_cart_id
    return None


def _parse_response(response: requests.Response) -> tuple[bool, str]:
    succeeded, message, _ = _parse_response_payload(response)
    return succeeded, message


def _build_checkout_payload(
    *,
    user_id: int,
    payment_method: str,
    shipping_full_name: str,
    shipping_phone: str,
    shipping_address_line: str,
    shipping_city: str,
    shipping_state: str,
    shipping_postal_code: str,
    shipping_country: str,
    cart_id: str | None = None,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "user_id": user_id,
        "session_id": STREAMLIT_SESSION_ID,
        "currency": "INR",
        "payment_method": payment_method,
        "shipping_full_name": shipping_full_name,
        "shipping_phone": shipping_phone,
        "shipping_address_line": shipping_address_line,
        "shipping_city": shipping_city,
        "shipping_state": shipping_state,
        "shipping_postal_code": shipping_postal_code,
        "shipping_country": shipping_country,
    }
    if cart_id:
        payload["cart_id"] = cart_id
    return payload


def _parse_response_payload(
    response: requests.Response,
) -> tuple[bool, str, dict[str, object]]:
    payload: Mapping[str, object]
    try:
        raw_payload = response.json()
    except ValueError:
        raw_payload = {}

    if isinstance(raw_payload, Mapping):
        payload = raw_payload
    else:
        payload = {}

    message = str(payload.get("message", "Request completed."))
    return response.ok, message, dict(payload)


def _get_shopping_state(
    url: str,
    *,
    params: Mapping[str, object] | None = None,
) -> tuple[bool, str, dict[str, object]]:
    return _get_state(url, params=params)


def _get_state(
    url: str,
    *,
    params: Mapping[str, object] | None = None,
) -> tuple[bool, str, dict[str, object]]:
    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.RequestException as exc:
        return False, str(exc), {}

    return _parse_response_payload(response)

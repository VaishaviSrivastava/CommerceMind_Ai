from __future__ import annotations

from datetime import datetime

import streamlit as st

from dashboard.components.authenticated_sidebar import (
    render_authenticated_sidebar,
    require_authenticated_user,
)
from dashboard.components.shopping_actions import (
    get_order_history_state,
    pop_shopping_feedback,
)


def _format_order_date(value: object) -> str:
    if not isinstance(value, str) or not value:
        return "Date unavailable"

    try:
        parsed_value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value

    return parsed_value.strftime("%d %b %Y, %I:%M %p")


def _format_label(value: object, fallback: str = "Unknown") -> str:
    cleaned_value = str(value or "").strip()
    if not cleaned_value:
        return fallback
    return cleaned_value.replace("_", " ").title()


def _format_text(value: object, fallback: str = "Unknown") -> str:
    cleaned_value = str(value or "").strip()
    return cleaned_value or fallback


def _iter_shipping_fields(shipping_address: object) -> list[tuple[str, str]]:
    if not isinstance(shipping_address, dict):
        return []

    field_definitions = [
        ("Full Name", shipping_address.get("full_name")),
        ("Phone", shipping_address.get("phone")),
        ("Address", shipping_address.get("address_line")),
        ("City", shipping_address.get("city")),
        ("State", shipping_address.get("state")),
        ("Postal Code", shipping_address.get("postal_code")),
        ("Country", shipping_address.get("country")),
    ]
    return [
        (label, str(value).strip())
        for label, value in field_definitions
        if str(value or "").strip()
    ]


st.set_page_config(
    page_title="Orders",
    layout="wide",
)

session_payload, user_payload = require_authenticated_user()
render_authenticated_sidebar(
    current_page="orders",
    user_payload=user_payload,
)

feedback = pop_shopping_feedback()
if feedback:
    feedback_message = str(feedback.get("message", "Action completed."))
    if bool(feedback.get("success")):
        st.success(feedback_message)
    else:
        st.error(feedback_message)

orders_ok, orders_message, orders_state = get_order_history_state()
orders = orders_state.get("orders", []) if orders_ok else []

st.title("Your Orders")
st.caption("Track completed checkouts and open any purchased product again.")

summary_col, spend_col, product_col, cart_col = st.columns([1.1, 1.3, 1, 1])
with summary_col:
    st.metric("Orders", len(orders))
with spend_col:
    total_spend = sum(float(order.get("total_amount", 0.0)) for order in orders)
    st.metric("Total Spend", f"Rs. {total_spend:,.2f}")
with product_col:
    if st.button("Back to Products", use_container_width=True):
        st.switch_page("pages/products.py")
with cart_col:
    if st.button("Open Cart", use_container_width=True):
        st.switch_page("pages/cart.py")

if not orders_ok:
    st.error(f"Orders could not be loaded: {orders_message}")
    st.stop()

if not orders:
    st.info("You have not placed any orders yet.")
    st.stop()

for order in orders:
    with st.container(border=True):
        order_number = str(order.get("order_number") or f"Order #{order.get('order_id', '')}")
        total_amount = float(order.get("total_amount", 0.0))
        order_date = _format_order_date(order.get("order_date"))
        shipping_address = order.get("shipping_address", {})
        status_col, payment_col, date_col, total_col = st.columns([1.1, 1.2, 1.7, 1.1])

        st.markdown(f"### {order_number}")
        with status_col:
            st.caption(f"Status: {_format_label(order.get('status'))}")
        with payment_col:
            st.caption(
                "Payment: "
                f"{_format_text(order.get('payment_method'))} "
                f"({_format_label(order.get('payment_status'))})"
            )
        with date_col:
            st.caption(f"Placed: {order_date}")
        with total_col:
            st.caption(f"Total: Rs. {total_amount:,.2f}")

        shipping_fields = _iter_shipping_fields(shipping_address)
        if shipping_fields:
            st.caption("Delivery Address")
            for label, value in shipping_fields:
                st.write(f"**{label}:** {value}")

        st.markdown("---")

        items = order.get("items", [])
        for item in items if isinstance(items, list) else []:
            product_id = int(item.get("product_id", 0))
            image_col, details_col, action_col = st.columns([0.8, 3.1, 1.2])

            with image_col:
                image_urls = item.get("image_urls") or []
                if image_urls:
                    st.image(image_urls[0], use_container_width=True)

            with details_col:
                st.markdown(f"**{item.get('product_name', 'Unknown product')}**")
                st.caption(item.get("brand") or "Unknown brand")
                st.write(
                    f"Qty: {int(item.get('quantity', 0))} x Rs. {float(item.get('unit_price', 0.0)):,.2f}"
                )
                st.write(f"Line Total: Rs. {float(item.get('line_total', 0.0)):,.2f}")

            with action_col:
                if st.button(
                    "View Product",
                    key=f"order_view_{order.get('order_id')}_{product_id}",
                    use_container_width=True,
                    disabled=product_id <= 0,
                ):
                    st.session_state["selected_product"] = product_id
                    st.switch_page("pages/product_details.py")

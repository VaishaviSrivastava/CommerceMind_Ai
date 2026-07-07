import streamlit as st

from dashboard.components.authenticated_sidebar import (
    render_authenticated_sidebar,
    require_authenticated_user,
)
from dashboard.components.checkout_panel import (
    CHECKOUT_ADDRESS_EXPANDED_KEY,
    render_checkout_panel,
)
from dashboard.components.shopping_actions import (
    checkout_cart,
    format_order_feedback_message,
    get_cart_state,
    pop_shopping_feedback,
    remove_product_from_cart,
    store_shopping_feedback,
    update_cart_product_quantity,
)


st.set_page_config(
    page_title="Cart",
    layout="wide",
)

session_payload, user_payload = require_authenticated_user()
render_authenticated_sidebar(
    current_page="cart",
    user_payload=user_payload,
)

feedback = pop_shopping_feedback()
if feedback:
    feedback_message = str(feedback.get("message", "Action completed."))
    if bool(feedback.get("success")):
        st.success(feedback_message)
    else:
        st.error(feedback_message)

cart_ok, cart_message, cart_state = get_cart_state()
cart_items = cart_state.get("items", []) if cart_ok else []
cart_summary = cart_state.get("summary", {}) if cart_ok else {}
cart_total_quantity = int(cart_summary.get("total_quantity", 0)) if cart_ok else 0
cart_total_amount = float(cart_summary.get("total_amount", 0.0)) if cart_ok else 0.0

st.title("Your Cart")
st.caption("Update quantity, review payment details, and place the order from your cart.")

top_col, amount_col, product_col, wishlist_col, orders_col = st.columns([1.2, 1.2, 1, 1, 1])
with top_col:
    st.metric("Cart Quantity", cart_total_quantity)
with amount_col:
    st.metric("Cart Value", f"Rs. {cart_total_amount:,.2f}")
with product_col:
    if st.button("Back to Products", use_container_width=True):
        st.switch_page("pages/products.py")
with wishlist_col:
    if st.button("Open Wishlist", use_container_width=True):
        st.switch_page("pages/wishlist.py")
with orders_col:
    if st.button("Open Orders", use_container_width=True):
        st.switch_page("pages/orders.py")

if not cart_ok:
    st.error(f"Cart could not be loaded: {cart_message}")
    st.stop()

if not cart_items:
    st.info("Your cart is empty right now.")
    st.stop()

for item in cart_items:
    product_id = int(item["product_id"])
    current_quantity = int(item.get("quantity", 1))
    max_quantity = max(current_quantity, int(item.get("stock_quantity", 1)), 1)

    with st.container(border=True):
        image_col, details_col, quantity_col, action_col = st.columns([1, 3.1, 1.3, 1.4])

        with image_col:
            image_urls = item.get("image_urls") or []
            if image_urls:
                st.image(image_urls[0], use_container_width=True)

        with details_col:
            st.markdown(f"### {item['product_name']}")
            st.caption(item.get("brand") or "Unknown brand")
            st.write(f"Unit Price: Rs. {float(item.get('price', 0.0)):,.2f}")
            st.write(f"Line Total: Rs. {float(item.get('line_total', 0.0)):,.2f}")
            if int(item.get("stock_quantity", 0)) > 0:
                st.success("In Stock")
            else:
                st.error("Out of Stock")

        with quantity_col:
            selected_quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=max_quantity,
                value=current_quantity,
                key=f"cart_quantity_{product_id}",
            )

            if st.button(
                "Update",
                key=f"cart_update_{product_id}",
                use_container_width=True,
            ):
                action_succeeded, action_message = update_cart_product_quantity(
                    product_id,
                    int(selected_quantity),
                )
                store_shopping_feedback(
                    success=action_succeeded,
                    message=action_message,
                )
                st.rerun()

        with action_col:
            if st.button(
                "View",
                key=f"cart_view_{product_id}",
                use_container_width=True,
            ):
                st.session_state["selected_product"] = product_id
                st.switch_page("pages/product_details.py")

            if st.button(
                "Remove",
                key=f"cart_remove_{product_id}",
                use_container_width=True,
            ):
                action_succeeded, action_message = remove_product_from_cart(product_id)
                store_shopping_feedback(
                    success=action_succeeded,
                    message=action_message,
                )
                st.rerun()

st.markdown("---")
st.subheader("Billing Summary")
st.write(f"Unique Products: {len(cart_items)}")
st.write(f"Total Quantity: {cart_total_quantity}")
st.markdown(f"## Total Bill: Rs. {cart_total_amount:,.2f}")
checkout_details = render_checkout_panel(
    user_payload,
    helper_text="Delivery address and payment details will be saved with this cart order.",
)

st.markdown("---")
st.subheader("Confirm Order")
st.caption("Place the order from here. Your cart will stay unchanged unless the order is created successfully.")
place_order_col, view_orders_col = st.columns([2.2, 1])

with place_order_col:
    if st.button("Place Order", use_container_width=True):
        checkout_succeeded, checkout_message, checkout_payload = checkout_cart(
            payment_method=checkout_details["payment_method"],
            shipping_full_name=checkout_details["shipping_full_name"],
            shipping_phone=checkout_details["shipping_phone"],
            shipping_address_line=checkout_details["shipping_address_line"],
            shipping_city=checkout_details["shipping_city"],
            shipping_state=checkout_details["shipping_state"],
            shipping_postal_code=checkout_details["shipping_postal_code"],
            shipping_country=checkout_details["shipping_country"],
        )
        if checkout_succeeded:
            confirmation_message = (
                "Order placed successfully. Showing your order confirmation in My Orders. "
                f"{format_order_feedback_message(checkout_message, checkout_payload)}"
            )
            store_shopping_feedback(
                success=True,
                message=confirmation_message,
            )
            st.session_state[CHECKOUT_ADDRESS_EXPANDED_KEY] = False
            st.switch_page("pages/orders.py")
        else:
            store_shopping_feedback(
                success=False,
                message=checkout_message,
            )
            st.rerun()

with view_orders_col:
    if st.button("View Orders", use_container_width=True):
        st.switch_page("pages/orders.py")

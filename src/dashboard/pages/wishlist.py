import streamlit as st

from dashboard.components.authenticated_sidebar import (
    render_authenticated_sidebar,
    require_authenticated_user,
)
from dashboard.components.shopping_actions import (
    get_wishlist_state,
    pop_shopping_feedback,
    remove_product_from_wishlist,
    store_shopping_feedback,
)


st.set_page_config(
    page_title="Wishlist",
    layout="wide",
)

session_payload, user_payload = require_authenticated_user()
render_authenticated_sidebar(
    current_page="wishlist",
    user_payload=user_payload,
)

feedback = pop_shopping_feedback()
if feedback:
    feedback_message = str(feedback.get("message", "Action completed."))
    if bool(feedback.get("success")):
        st.success(feedback_message)
    else:
        st.error(feedback_message)

wishlist_ok, wishlist_message, wishlist_state = get_wishlist_state()
wishlist_items = wishlist_state.get("items", []) if wishlist_ok else []
wishlist_count = int(wishlist_state.get("count", 0)) if wishlist_ok else 0

st.title("Your Wishlist")
st.caption("Review saved products and remove anything you no longer want.")

top_col, product_col, cart_col = st.columns([2.5, 1, 1])
with top_col:
    st.metric("Saved Items", wishlist_count)
with product_col:
    if st.button("Back to Products", use_container_width=True):
        st.switch_page("pages/products.py")
with cart_col:
    if st.button("Open Cart", use_container_width=True):
        st.switch_page("pages/cart.py")

if not wishlist_ok:
    st.error(f"Wishlist could not be loaded: {wishlist_message}")
    st.stop()

if not wishlist_items:
    st.info("Your wishlist is empty right now.")
    st.stop()

for item in wishlist_items:
    with st.container(border=True):
        image_col, details_col, action_col = st.columns([1, 3.4, 1.2])

        with image_col:
            image_urls = item.get("image_urls") or []
            if image_urls:
                st.image(image_urls[0], use_container_width=True)

        with details_col:
            st.markdown(f"### {item['product_name']}")
            st.caption(item.get("brand") or "Unknown brand")
            st.write(f"Rs. {float(item.get('price', 0.0)):,.2f}")
            if int(item.get("stock_quantity", 0)) > 0:
                st.success("In Stock")
            else:
                st.error("Out of Stock")

        with action_col:
            if st.button(
                "View",
                key=f"wishlist_view_{item['product_id']}",
                use_container_width=True,
            ):
                st.session_state["selected_product"] = item["product_id"]
                st.switch_page("pages/product_details.py")

            if st.button(
                "Remove",
                key=f"wishlist_remove_{item['product_id']}",
                use_container_width=True,
            ):
                action_succeeded, action_message = remove_product_from_wishlist(
                    int(item["product_id"])
                )
                store_shopping_feedback(
                    success=action_succeeded,
                    message=action_message,
                )
                st.rerun()

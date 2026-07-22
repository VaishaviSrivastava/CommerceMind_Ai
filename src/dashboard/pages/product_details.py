import pandas as pd
import requests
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
    add_product_to_cart,
    add_product_to_wishlist,
    buy_product_now,
    format_order_feedback_message,
    get_product_reviews,
    pop_shopping_feedback,
    store_shopping_feedback,
    submit_product_review,
)

RECOMMENDATION_URL = "http://127.0.0.1:8000/recommendations"
API_URL = "http://127.0.0.1:8000/products"
VIEW_URL = "http://127.0.0.1:8000/products/view"


def _find_current_user_review(
    reviews: list[dict[str, object]],
    user_id: int,
) -> dict[str, object] | None:
    for review in reviews:
        try:
            if int(review.get("user_id", 0)) == user_id:
                return review
        except (TypeError, ValueError):
            continue
    return None


def _format_timestamp(value: object) -> str:
    if not isinstance(value, str) or not value:
        return "Date unavailable"

    try:
        parsed_value = pd.to_datetime(value)
    except (TypeError, ValueError):
        return value

    return parsed_value.strftime("%d %b %Y, %I:%M %p")


st.set_page_config(
    page_title="Product Details",
    layout="wide",
)

session_payload, user_payload = require_authenticated_user()
render_authenticated_sidebar(
    current_page="product_details",
    user_payload=user_payload,
)

if "selected_product" not in st.session_state:
    st.warning("No product selected.")
    st.stop()

feedback = pop_shopping_feedback()
if feedback:
    feedback_message = str(feedback.get("message", "Action completed."))
    if bool(feedback.get("success")):
        st.success(feedback_message)
    else:
        st.error(feedback_message)

product_id = st.session_state["selected_product"]
user_id = int(session_payload["user_id"])


try:
    response = requests.get(f"{API_URL}/{product_id}", timeout=10)
except requests.RequestException as exc:
    st.error(f"Could not load product details.\n\n{exc}")
    st.stop()

if response.status_code != 200:
    st.error("Product not found.")
    st.stop()

product = response.json()
reviews_ok, reviews_message, reviews_state = get_product_reviews(product_id)
reviews = reviews_state.get("reviews", []) if reviews_ok else []
current_user_review = _find_current_user_review(reviews, user_id)


try:
    requests.post(
        VIEW_URL,
        json={
            "user_id": user_id,
            "product_id": product_id,
            "session_id": "streamlit",
            "source": "Product Details",
        },
        timeout=10,
    )
except requests.RequestException:
    pass


header_col, back_col = st.columns([4, 1])
with header_col:
    st.title(product["product_name"])
    st.caption("Product detail view")
with back_col:
    if st.button("Back to Products", use_container_width=True):
        st.switch_page("pages/products.py")


left_column, right_column = st.columns([1, 2])

with left_column:
    images = product.get("image_urls") or []
    if images:
        for image_url in images:
            st.image(image_url, use_container_width=True)
    else:
        st.image("assets/no_image.png", use_container_width=True)


with right_column:
    st.subheader(product.get("brand") or "Unknown brand")

    st.write(f"**Category:** {product['category']}")
    st.write(f"**Subcategory:** {product['sub_category']}")

    category_path = product.get("category_path") or []
    if category_path:
        st.write(" > ".join(category_path))

    st.write(f"Rating: {product['rating']} ({product['review_count']} reviews)")
    st.markdown(f"# Rs. {float(product['price']):,.2f}")

    if product["stock_quantity"] > 0:
        st.success("In Stock")
    else:
        st.error("Out of Stock")

    st.markdown("---")
    st.write(product.get("description") or "No description available.")
    st.markdown("---")
    st.subheader("Product Specifications")

    attributes = product.get("attributes") or {}
    if attributes:
        specification_df = pd.DataFrame(
            {
                "Specification": [
                    key.replace("_", " ").title()
                    for key in attributes.keys()
                ],
                "Value": [
                    "Yes" if value is True
                    else "No" if value is False
                    else str(value)
                    for value in attributes.values()
                ],
            }
        )
        st.table(specification_df)
    else:
        st.info("No specifications available.")

    st.markdown("---")

    max_cart_quantity = max(int(product.get("stock_quantity", 0)), 1)
    wishlist_col, quantity_col, cart_col = st.columns([1, 1, 1])

    with wishlist_col:
        if st.button("Add to Wishlist", use_container_width=True):
            action_succeeded, action_message = add_product_to_wishlist(product_id)
            store_shopping_feedback(
                success=action_succeeded,
                message=action_message,
            )
            st.rerun()

    with quantity_col:
        selected_quantity = st.number_input(
            "Cart Quantity",
            min_value=1,
            max_value=max_cart_quantity,
            value=1,
            disabled=int(product.get("stock_quantity", 0)) <= 0,
        )

    with cart_col:
        if st.button(
            "Add to Cart",
            use_container_width=True,
            disabled=int(product.get("stock_quantity", 0)) <= 0,
        ):
            action_succeeded, action_message = add_product_to_cart(
                product_id,
                int(selected_quantity),
            )
            store_shopping_feedback(
                success=action_succeeded,
                message=action_message,
            )
            st.rerun()

    st.subheader("Buy This Product")
    purchase_total = float(product.get("price", 0.0)) * int(selected_quantity)
    st.write(f"Selected Quantity: {int(selected_quantity)}")
    st.write(f"Order Total: Rs. {purchase_total:,.2f}")
    checkout_details = render_checkout_panel(
        user_payload,
        helper_text="Choose card, UPI, net banking, or cash on delivery for this order.",
    )

    purchase_action_col, orders_action_col = st.columns([1.6, 1])
    with purchase_action_col:
        if st.button(
            "Place Order Now",
            use_container_width=True,
            disabled=int(product.get("stock_quantity", 0)) <= 0,
        ):
            purchase_succeeded, purchase_message, purchase_payload = buy_product_now(
                product_id=product_id,
                quantity=int(selected_quantity),
                payment_method=checkout_details["payment_method"],
                shipping_full_name=checkout_details["shipping_full_name"],
                shipping_phone=checkout_details["shipping_phone"],
                shipping_address_line=checkout_details["shipping_address_line"],
                shipping_city=checkout_details["shipping_city"],
                shipping_state=checkout_details["shipping_state"],
                shipping_postal_code=checkout_details["shipping_postal_code"],
                shipping_country=checkout_details["shipping_country"],
            )
            if purchase_succeeded:
                store_shopping_feedback(
                    success=True,
                    message=format_order_feedback_message(purchase_message, purchase_payload),
                )
                st.session_state[CHECKOUT_ADDRESS_EXPANDED_KEY] = False
                st.switch_page("pages/orders.py")
            else:
                store_shopping_feedback(
                    success=False,
                    message=purchase_message,
                )
                st.rerun()

    with orders_action_col:
        if st.button("View Orders", use_container_width=True):
            st.switch_page("pages/orders.py")

    st.markdown("---")

st.header("Ratings & Reviews")

rating_col, review_count_col = st.columns(2)
with rating_col:
    st.metric("Average Rating", f"{float(product.get('rating', 0.0)):.1f} / 5")
with review_count_col:
    st.metric("Reviews", int(product.get("review_count", 0)))

if current_user_review:
    st.caption("You can update your rating and review anytime.")

with st.form("product_review_form", clear_on_submit=False):
    selected_rating = st.select_slider(
        "Your Rating",
        options=[1, 2, 3, 4, 5],
        value=int(current_user_review.get("rating", 5)) if current_user_review else 5,
    )
    review_title = st.text_input(
        "Review Title",
        value=str(current_user_review.get("review_title") or "") if current_user_review else "",
        max_chars=120,
    )
    review_text = st.text_area(
        "Write Review",
        value=str(current_user_review.get("review_text") or "") if current_user_review else "",
        height=140,
        max_chars=1000,
    )
    submitted = st.form_submit_button("Submit Review", use_container_width=True)

if submitted:
    action_succeeded, action_message, _ = submit_product_review(
        product_id,
        rating=int(selected_rating),
        review_title=review_title,
        review_text=review_text,
    )
    store_shopping_feedback(
        success=action_succeeded,
        message=action_message,
    )
    st.rerun()

if not reviews_ok:
    st.warning(f"Reviews could not be loaded: {reviews_message}")
elif not reviews:
    st.info("No reviews yet. Be the first to rate this product.")
else:
    for review in reviews:
        with st.container(border=True):
            reviewer_col, meta_col = st.columns([3.2, 1.4])
            with reviewer_col:
                st.markdown(f"**{review.get('reviewer_name', 'Anonymous')}**")
            with meta_col:
                st.caption(_format_timestamp(review.get("review_date")))

            st.write(f"Rating: {int(review.get('rating', 0))} / 5")
            if bool(review.get("is_verified_purchase")):
                st.caption("Verified purchase")

            review_title_value = str(review.get("review_title") or "").strip()
            review_text_value = str(review.get("review_text") or "").strip()
            if review_title_value:
                st.markdown(f"**{review_title_value}**")
            if review_text_value:
                st.write(review_text_value)
            if not review_title_value and not review_text_value:
                st.caption("No written review provided.")

st.markdown("---")


st.markdown("---")

st.header("🤖 AI Similar Products")

try:
    recommendation_response = requests.get(
        f"{RECOMMENDATION_URL}/similar/{product_id}",
        timeout=10,
    )

except requests.RequestException as exc:
    st.error(f"Could not load AI recommendations.\n\n{exc}")
    st.stop()

if recommendation_response.status_code == 200:

    recommendations = recommendation_response.json()

    if not recommendations:
        st.info("No similar products found.")

    else:

        columns = st.columns(4)

        for index, item in enumerate(recommendations):

            with columns[index % 4]:

                with st.container(border=True):

                    images = item.get("image_urls") or []

                    if images:
                        st.image(
                            images[0],
                            use_container_width=True,
                        )

                    st.markdown(
                        f"### {item['product_name']}"
                    )

                    st.caption(item.get("brand") or "")

                    st.write(
                        f"⭐ {item['rating']}"
                    )

                    st.write(
                        f"₹ {float(item['price']):,.2f}"
                    )

                    st.caption(
                        f"AI Similarity : {item['score']:.2f}"
                    )

                    if st.button(
                        "View Product",
                        key=f"ai_{item['product_id']}",
                        use_container_width=True,
                    ):
                        st.session_state["selected_product"] = item["product_id"]
                        st.rerun()

else:

    st.warning("Could not load AI recommendations.")
import requests
import streamlit as st

from dashboard.components.authenticated_sidebar import (
    render_authenticated_sidebar,
    require_authenticated_user,
)
from dashboard.components.shopping_actions import (
    add_product_to_cart,
    add_product_to_wishlist,
    get_cart_state,
    get_wishlist_state,
    pop_shopping_feedback,
    store_shopping_feedback,
)


API_URL = "http://127.0.0.1:8000/products/"
PAGE_SIZE = 20
CARDS_PER_ROW = 4


st.set_page_config(
    page_title="Products",
    layout="wide",
)

session_payload, user_payload = require_authenticated_user()
render_authenticated_sidebar(
    current_page="products",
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
cart_ok, cart_message, cart_state = get_cart_state()

wishlist_count = int(wishlist_state.get("count", 0)) if wishlist_ok else 0
cart_summary = cart_state.get("summary", {}) if cart_ok else {}
cart_total_quantity = int(cart_summary.get("total_quantity", 0)) if cart_ok else 0
cart_total_amount = float(cart_summary.get("total_amount", 0.0)) if cart_ok else 0.0

st.title("CommerceMind AI Storefront")
st.caption("Browse products and open your cart or wishlist from the buttons below.")

if not wishlist_ok:
    st.warning(f"Wishlist could not be loaded: {wishlist_message}")

if not cart_ok:
    st.warning(f"Cart could not be loaded: {cart_message}")


top_col, wishlist_col, cart_col = st.columns([2.3, 1, 1])
with top_col:
    st.markdown("### Shopping Actions")
with wishlist_col:
    if st.button(
        f"Open Wishlist ({wishlist_count})",
        use_container_width=True,
    ):
        st.switch_page("pages/wishlist.py")
with cart_col:
    if st.button(
        f"Open Cart ({cart_total_quantity})",
        use_container_width=True,
    ):
        st.switch_page("pages/cart.py")


m1, m2, m3 = st.columns(3)
m1.metric("Wishlist", wishlist_count)
m2.metric("Cart Quantity", cart_total_quantity)
m3.metric("Cart Value", f"Rs. {cart_total_amount:,.2f}")


try:
    response = requests.get(API_URL, timeout=10)
    if response.status_code == 200:
        products = response.json()
    else:
        st.error("Could not load products.")
        st.stop()
except requests.RequestException as exc:
    st.error(f"Backend not running.\n\n{exc}")
    st.stop()


categories = ["All"] + sorted(
    {
        product["category"]
        for product in products
    }
)
brands = ["All"] + sorted(
    {
        product["brand"]
        for product in products
        if product["brand"]
    }
)


filter_col, category_col, brand_col, sort_col = st.columns([3, 2, 2, 2])

with filter_col:
    search = st.text_input(
        "Search",
        placeholder="Search products...",
    )

with category_col:
    selected_category = st.selectbox("Category", categories)

with brand_col:
    selected_brand = st.selectbox("Brand", brands)

with sort_col:
    sort_option = st.selectbox(
        "Sort",
        [
            "Default",
            "Price: Low to High",
            "Price: High to Low",
            "Highest Rated",
        ],
    )


filtered_products = list(products)

if search:
    filtered_products = [
        product
        for product in filtered_products
        if search.lower() in product["product_name"].lower()
    ]

if selected_category != "All":
    filtered_products = [
        product
        for product in filtered_products
        if product["category"] == selected_category
    ]

if selected_brand != "All":
    filtered_products = [
        product
        for product in filtered_products
        if product["brand"] == selected_brand
    ]


if sort_option == "Price: Low to High":
    filtered_products.sort(key=lambda product: product["price"])
elif sort_option == "Price: High to Low":
    filtered_products.sort(
        key=lambda product: product["price"],
        reverse=True,
    )
elif sort_option == "Highest Rated":
    filtered_products.sort(
        key=lambda product: product["rating"],
        reverse=True,
    )


total_products = len(filtered_products)
total_pages = max(1, (total_products + PAGE_SIZE - 1) // PAGE_SIZE)

page = st.number_input(
    "Page",
    min_value=1,
    max_value=total_pages,
    value=1,
)

start_index = (page - 1) * PAGE_SIZE
end_index = start_index + PAGE_SIZE
filtered_products = filtered_products[start_index:end_index]

st.success(f"Showing {len(filtered_products)} products")
st.markdown("---")


columns = st.columns(CARDS_PER_ROW)

for index, product in enumerate(filtered_products):
    with columns[index % CARDS_PER_ROW]:
        with st.container(border=True):
            images = product.get("image_urls") or []
            image_url = images[0] if images else None

            if image_url:
                st.image(image_url, use_container_width=True)
            else:
                st.image("assets/no_image.png", use_container_width=True)

            name = product["product_name"]
            if len(name) > 55:
                name = f"{name[:55]}..."

            st.markdown(f"### {name}")
            st.caption(product["brand"] or "Unknown brand")
            st.write(f"Rating: {product['rating']} ({product['review_count']} reviews)")
            st.markdown(f"## Rs. {float(product['price']):,.2f}")

            if product["stock_quantity"] > 0:
                st.success("In Stock")
            else:
                st.error("Out of Stock")

            wishlist_col, cart_col = st.columns(2)

            with wishlist_col:
                if st.button(
                    "Wishlist",
                    key=f"wish_{product['product_id']}",
                    use_container_width=True,
                ):
                    action_succeeded, action_message = add_product_to_wishlist(
                        product["product_id"]
                    )
                    store_shopping_feedback(
                        success=action_succeeded,
                        message=action_message,
                    )
                    st.rerun()

            with cart_col:
                if st.button(
                    "Add to Cart",
                    key=f"cart_{product['product_id']}",
                    use_container_width=True,
                ):
                    action_succeeded, action_message = add_product_to_cart(
                        product["product_id"]
                    )
                    store_shopping_feedback(
                        success=action_succeeded,
                        message=action_message,
                    )
                    st.rerun()

            if st.button(
                "View Details",
                key=f"view_{product['product_id']}",
                use_container_width=True,
            ):
                st.session_state["selected_product"] = product["product_id"]
                st.switch_page("pages/product_details.py")

import streamlit as st
import requests
import pandas as pd


API_URL = "http://127.0.0.1:8000/products"

st.set_page_config(
    page_title="Product Details",
    layout="wide",
)

if "selected_product" not in st.session_state:
    st.warning("No product selected.")
    st.stop()

product_id = st.session_state["selected_product"]

response = requests.get(
    f"{API_URL}/{product_id}"
)

if response.status_code != 200:
    st.error("Product not found.")
    st.stop()

product = response.json()


# Log view
from utils.auth_middleware import AUTH_SESSION_KEY, is_session_active

session = st.session_state.get(AUTH_SESSION_KEY)

if not is_session_active(session):
    st.warning("Please login first.")
    st.stop()

user_id = session["user_id"]

# Log view
view_response = requests.post(
    "http://127.0.0.1:8000/products/view",
    json={
        "user_id": user_id,
        "product_id": product_id,
        "session_id": "streamlit",
        "source": "Product Details",
    },
)



left, right = st.columns([1, 2])

with left:

    images = product.get("image_urls", [])

    if images:
        for img in images:
            st.image(img, use_container_width=True)
    else:
        st.image("assets/no_image.png")

with right:

    st.title(product["product_name"])

    st.subheader(product["brand"])
    

    st.write(f"**Category:** {product['category']}")
    st.write(f"**Subcategory:** {product['sub_category']}")
    st.write(
    " > ".join(product["category_path"])
)


    st.write(
    f"⭐ {product['rating']} ({product['review_count']} Reviews)"
)
    

    st.markdown(f"# ₹{float(product['price']):,.2f}")

    if product["stock_quantity"] > 0:
        st.success("🟢 In Stock")
    else:
        st.error("🔴 Out of Stock")

    st.markdown("---")

    st.write(product["description"])
    st.markdown("---")
    st.subheader("📋 Product Specifications")

    attributes = product.get("attributes")

    if attributes:

        specification_df = pd.DataFrame({
            "Specification": [
                key.replace("_", " ").title()
                for key in attributes.keys()
            ],
            "Value": [
                "Yes" if value is True
                else "No" if value is False
                else str(value)
                for value in attributes.values()
            ]
        })

        st.table(specification_df)

    else:
        st.info("No specifications available.")

    st.markdown("---")

    st.button("❤️ Add to Wishlist")

    st.button("🛒 Add to Cart")

    st.markdown("---")
st.header("🛍 Related Products")

response = requests.get(
    f"{API_URL}/{product_id}/related"
)

if response.status_code == 200:

    related = response.json()

    cols = st.columns(4)

    for i, item in enumerate(related):

        with cols[i]:

            with st.container(border=True):

                images = item.get("image_urls", [])

                if images:
                    st.image(
                        images[0],
                        use_container_width=True,
                    )

                st.write(item["product_name"])

                st.write(f"⭐ {item['rating']}")

                st.write(f"₹{item['price']:,.2f}")

                if st.button(
                    "View",
                    key=f"related_{item['product_id']}"
                ):
                    st.session_state["selected_product"] = item["product_id"]
                    st.rerun()
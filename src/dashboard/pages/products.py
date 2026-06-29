import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:5000/products/"


st.set_page_config(
    page_title="Products",
    layout="wide"
)

st.title("🛍 CommerceMind AI - Products")

# -----------------------------
# Load Products
# -----------------------------
try:
    response = requests.get(API_URL)

    if response.status_code == 200:
        products = response.json()
    else:
        st.error("Could not load products.")
        st.stop()

except Exception as e:
    st.error(f"Backend not running.\n\n{e}")
    st.stop()
# -----------------------------
# Categories & Brands
# -----------------------------
categories = ["All"] + sorted(
    list(set(product["category"] for product in products))
)

brands = ["All"] + sorted(
    list(
        set(
            product["brand"]
            for product in products
            if product["brand"]
        )
    )
)





# -----------------------------
# Dashboard Metrics
# -----------------------------

m1, m2, m3 = st.columns(3)

m1.metric("Products", len(products))
m2.metric("Categories", len(categories) - 1)
m3.metric("Brands", len(brands) - 1)

# -----------------------------
# Filters
# -----------------------------

col1, col2, col3, col4 = st.columns([3, 2, 2, 2])

with col1:
    search = st.text_input(
        "🔍 Search",
        placeholder="Search products..."
    )

with col2:
    selected_category = st.selectbox(
        "📂 Category",
        categories
    )

with col3:
    selected_brand = st.selectbox(
        "🏷 Brand",
        brands
    )

with col4:
    sort_option = st.selectbox(
        "↕ Sort",
        [
            "Default",
            "Price: Low to High",
            "Price: High to Low",
            "Highest Rated",
        ],
    )

filtered_products = products

# Search
if search:
    filtered_products = [
        p for p in filtered_products
        if search.lower() in p["product_name"].lower()
    ]

# Category
if selected_category != "All":
    filtered_products = [
        p for p in filtered_products
        if p["category"] == selected_category
    ]

# Brand
if selected_brand != "All":
    filtered_products = [
        p for p in filtered_products
        if p["brand"] == selected_brand
    ]


if sort_option == "Price: Low to High":
    filtered_products.sort(key=lambda x: x["price"])

elif sort_option == "Price: High to Low":
    filtered_products.sort(
        key=lambda x: x["price"],
        reverse=True,
    )

elif sort_option == "Highest Rated":
    filtered_products.sort(
        key=lambda x: x["rating"],
        reverse=True,
    )

st.success(
    f"Showing {len(filtered_products)} products"
)

st.markdown("---")

cols = st.columns(4)

for i, product in enumerate(filtered_products):

    with cols[i % 4]:

        with st.container(border=True):

            st.image(
                product["image_url"],
                use_container_width=True,
            )

            st.markdown(f"### {product['product_name']}")

            st.caption(product["brand"])

            st.write(f"⭐ {product['rating']}")

            st.markdown(
                f"## ₹{float(product['price']):,.2f}"
            )

            if product["stock_quantity"] > 0:
                st.success("🟢 In Stock")
            else:
                st.error("🔴 Out of Stock")

            col1, col2 = st.columns(2)

            with col1:
                st.button(
                    "❤️ Wishlist",
                    key=f"wish_{product['product_id']}",
                    use_container_width=True,
                )

            with col2:
                st.button(
                    "🛒 Cart",
                    key=f"cart_{product['product_id']}",
                    use_container_width=True,
                )

            if st.button(
                "👁 View Details",
                key=f"view_{product['product_id']}",
                use_container_width=True,
            ):
                st.session_state["selected_product"] = product["product_id"]
                st.switch_page("pages/product_details.py")

        


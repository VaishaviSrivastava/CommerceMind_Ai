from __future__ import annotations

from collections.abc import Mapping

import streamlit as st

from dashboard.components.checkout_panel import CHECKOUT_STATE_KEYS
from dashboard.components.shopping_actions import CART_SESSION_KEY, SHOPPING_FEEDBACK_KEY
from utils.auth_middleware import AUTH_SESSION_KEY, AUTH_USER_KEY, is_session_active


FLASH_KEY = "commercemind_auth_flash"


def require_authenticated_user() -> tuple[dict[str, object], dict[str, object]]:
    session_payload = st.session_state.get(AUTH_SESSION_KEY)
    user_payload = st.session_state.get(AUTH_USER_KEY)

    if not is_session_active(session_payload) or not isinstance(user_payload, Mapping):
        clear_auth_state()
        st.switch_page("app.py")
        st.stop()

    return dict(session_payload), dict(user_payload)


def render_authenticated_sidebar(
    *,
    current_page: str,
    user_payload: Mapping[str, object],
) -> None:
    _hide_default_sidebar_navigation()

    display_name = (
        user_payload.get("full_name")
        or user_payload.get("email")
        or "CommerceMind AI user"
    )

    with st.sidebar:
        st.markdown("## CommerceMind AI")
        st.caption(f"Signed in as {display_name}")
        st.markdown("---")

        if st.button(
            "Products",
            use_container_width=True,
            disabled=current_page == "products",
        ):
            st.switch_page("pages/products.py")

        if st.button(
            "Orders",
            use_container_width=True,
            disabled=current_page == "orders",
        ):
            st.switch_page("pages/orders.py")

        if st.button(
            "Profile",
            use_container_width=True,
            disabled=current_page == "profile",
        ):
            st.switch_page("pages/profile.py")

        if current_page == "product_details":
            st.info("Viewing a selected product.")

        st.markdown("---")

        if st.button("Logout", use_container_width=True):
            clear_auth_state()
            st.session_state[FLASH_KEY] = "Signed out successfully."
            st.switch_page("app.py")


def clear_auth_state() -> None:
    st.session_state.pop(AUTH_SESSION_KEY, None)
    st.session_state.pop(AUTH_USER_KEY, None)
    st.session_state.pop(CART_SESSION_KEY, None)
    st.session_state.pop(SHOPPING_FEEDBACK_KEY, None)
    for session_key in CHECKOUT_STATE_KEYS:
        st.session_state.pop(session_key, None)
    st.session_state.pop("selected_product", None)


def _hide_default_sidebar_navigation() -> None:
    st.markdown(
        """
        <style>
        [data-testid="stSidebarNav"] {
            display: none;
        }
        [data-testid="stSidebarNavSeparator"] {
            display: none;
        }
        [data-testid="stSidebar"] {
            border-right: 1px solid rgba(15, 23, 42, 0.08);
        }
        [data-testid="stSidebar"] .block-container {
            padding-top: 1.3rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

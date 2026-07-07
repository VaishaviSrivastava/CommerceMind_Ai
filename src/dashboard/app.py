from __future__ import annotations

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import streamlit as st

from utils.auth_middleware import AUTH_SESSION_KEY, AUTH_USER_KEY, is_session_active


FLASH_KEY = "commercemind_auth_flash"


def main() -> None:
    st.set_page_config(
        page_title="CommerceMind AI",
        page_icon="CM",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_page_style()

    flash_message = st.session_state.pop(FLASH_KEY, None)
    session_payload, user_payload = get_authenticated_state()
    if session_payload and user_payload:
        st.switch_page("pages/products.py")

    left, center, right = st.columns([1, 1.25, 1])
    with center:
        st.markdown('<div class="home-card">', unsafe_allow_html=True)
        st.markdown('<div class="brand-pill">CommerceMind AI</div>', unsafe_allow_html=True)
        st.markdown("<h1 class='hero-title'>Customer intelligence starts here</h1>", unsafe_allow_html=True)
        st.markdown(
            "<p class='hero-copy'>Launch the authentication flow, access recommendation workflows, and keep your storefront intelligence stack moving from one place.</p>",
            unsafe_allow_html=True,
        )

        if flash_message:
            st.success(flash_message)

        if session_payload and user_payload:
            render_signed_in_state(user_payload)
        else:
            render_guest_state()

        st.markdown("</div>", unsafe_allow_html=True)


def render_guest_state() -> None:
    st.markdown(
        "<p class='status-copy'>Sign in to continue, or create a new CommerceMind AI account to start working with the platform.</p>",
        unsafe_allow_html=True,
    )

    primary, secondary = st.columns(2)
    with primary:
        st.page_link("pages/login.py", label="Open Login", use_container_width=True)
    with secondary:
        st.page_link("pages/register.py", label="Create Account", use_container_width=True)


def render_signed_in_state(user_payload: dict[str, object]) -> None:
    display_name = user_payload.get("full_name") or user_payload.get("email") or "CommerceMind AI user"
    st.success(f"Signed in as {display_name}")
    st.markdown(
        "<p class='status-copy'>Your Streamlit session is active. You can open the login page, switch accounts, or continue into the rest of the dashboard as more pages are added.</p>",
        unsafe_allow_html=True,
    )

    primary, secondary = st.columns(2)
    with primary:
        st.page_link("pages/login.py", label="Open Login Page", use_container_width=True)
    with secondary:
        if st.button("Logout", use_container_width=True):
            clear_auth_state()
            st.session_state[FLASH_KEY] = "Signed out successfully."
            st.rerun()


def get_authenticated_state() -> tuple[dict[str, object] | None, dict[str, object] | None]:
    session_payload = st.session_state.get(AUTH_SESSION_KEY)
    user_payload = st.session_state.get(AUTH_USER_KEY)

    if not is_session_active(session_payload) or not isinstance(user_payload, dict):
        clear_auth_state()
        return None, None

    return dict(session_payload), user_payload


def clear_auth_state() -> None:
    st.session_state.pop(AUTH_SESSION_KEY, None)
    st.session_state.pop(AUTH_USER_KEY, None)


def apply_page_style() -> None:
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at top left, rgba(15, 118, 110, 0.18), transparent 30%),
                radial-gradient(circle at bottom right, rgba(249, 115, 22, 0.2), transparent 28%),
                linear-gradient(135deg, #eef5f4 0%, #f8fafc 48%, #fff7ed 100%);
        }
        [data-testid="stHeader"] {
            background: rgba(0, 0, 0, 0);
        }
        [data-testid="stSidebar"] {
            display: none;
        }
        .block-container {
            padding-top: 2.25rem;
            padding-bottom: 2rem;
        }
        .home-card {
            margin-top: 6vh;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid rgba(15, 23, 42, 0.08);
            border-radius: 28px;
            padding: 2.15rem;
            box-shadow: 0 32px 80px rgba(15, 23, 42, 0.15);
            backdrop-filter: blur(16px);
        }
        .brand-pill {
            display: inline-block;
            padding: 0.35rem 0.8rem;
            border-radius: 999px;
            background: rgba(15, 118, 110, 0.08);
            color: #0f766e;
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        .hero-title {
            margin: 1rem 0 0.5rem 0;
            color: #0f172a;
            font-size: 2.35rem;
            line-height: 1.02;
        }
        .hero-copy, .status-copy {
            color: #475569;
            font-size: 1rem;
            line-height: 1.7;
        }
        .stButton > button {
            border: none;
            border-radius: 999px;
            min-height: 3rem;
            font-weight: 700;
            background: linear-gradient(135deg, #0f766e 0%, #0ea5a4 100%);
            color: #ffffff;
            box-shadow: 0 16px 35px rgba(15, 118, 110, 0.28);
        }
        @media (max-width: 640px) {
            .home-card {
                margin-top: 2vh;
                padding: 1.4rem;
                border-radius: 22px;
            }
            .hero-title {
                font-size: 1.9rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


main()

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import streamlit as st

from database.database import SessionLocal
from services.auth_service import DependencyError, AuthService, ValidationError
from utils.auth_middleware import AUTH_SESSION_KEY, AUTH_USER_KEY, is_session_active

FLASH_KEY = "commercemind_auth_flash"


def main() -> None:
    st.set_page_config(
        page_title="CommerceMind AI | Register",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    apply_page_style()

    flash_message = st.session_state.pop(FLASH_KEY, None)
    session_payload, user_payload = get_authenticated_state()

    outer_left, outer_center, outer_right = st.columns([1, 1.15, 1])
    with outer_center:
        st.markdown('<div class="auth-card">', unsafe_allow_html=True)
        st.markdown(
            '<div class="brand-pill">CommerceMind AI</div>', unsafe_allow_html=True
        )
        st.markdown(
            "<h1 class='auth-title'>Create your account</h1>", unsafe_allow_html=True
        )
        st.markdown(
            "<p class='auth-subtitle'>Start building recommendation-driven customer journeys with a secure CommerceMind AI workspace.</p>",
            unsafe_allow_html=True,
        )

        if flash_message:
            st.success(flash_message)

        if session_payload and user_payload:
            render_signed_in_state(user_payload)
        else:
            render_register_form()

        st.markdown("</div>", unsafe_allow_html=True)


def render_signed_in_state(user_payload: dict[str, object]) -> None:
    display_name = (
        user_payload.get("full_name")
        or user_payload.get("email")
        or "CommerceMind AI user"
    )

    st.info(f"Your account is already active for {display_name}.")
    st.markdown(
        "<div class='signed-in-copy'>You can keep using the current session or sign out to create a different account.</div>",
        unsafe_allow_html=True,
    )

    col_primary, col_secondary = st.columns(2)
    with col_primary:
        if st.button("Stay Signed In", use_container_width=True):
            st.rerun()
    with col_secondary:
        if st.button("Logout", use_container_width=True):
            clear_auth_state()
            st.session_state[FLASH_KEY] = "Signed out successfully."
            st.rerun()

    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    render_login_navigation()


def render_register_form() -> None:
    helper_left, helper_right = st.columns([1, 1])
    with helper_left:
        show_password = st.checkbox("Show password", key="register_show_password")
    with helper_right:
        st.markdown(
            "<div class='helper-link'><a href='mailto:support@commercemind.ai?subject=Password%20Reset'>Forgot Password?</a></div>",
            unsafe_allow_html=True,
        )

    errors: list[str] = []

    with st.form("register_form", clear_on_submit=False):
        full_name = st.text_input("Full Name", placeholder="Alex Morgan")

        email = st.text_input("Email", placeholder="you@company.com")

        phone = st.text_input("Phone Number", placeholder="+91 9876543210")

        col1, col2 = st.columns(2)

        with col1:
            age_group = st.selectbox(
                "Age Group", ["18-24", "25-34", "35-44", "45-54", "55+"]
            )

        with col2:
            gender = st.selectbox(
                "Gender", ["Male", "Female", "Non-binary", "Prefer not to say"]
            )

        col3, col4 = st.columns(2)

        with col3:
            city = st.text_input("City", placeholder="Lucknow")

        with col4:
            country = st.text_input("Country", placeholder="India")

        password = st.text_input(
            "Password",
            type="default" if show_password else "password",
            placeholder="Create a secure password",
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="default" if show_password else "password",
            placeholder="Re-enter your password",
        )

        remember_me = st.checkbox("Keep me signed in", value=True)

        submitted = st.form_submit_button(
            "Create Account",
            use_container_width=True,
        )

    if submitted:
        try:
            with SessionLocal() as db:
                result = AuthService(db).register_user(
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    age_group=age_group,
                    gender_optional=gender,
                    city=city,
                    country=country,
                    password=password,
                    confirm_password=confirm_password,
                    remember_me=remember_me,
                )
            st.session_state[AUTH_SESSION_KEY] = result.session
            st.session_state[AUTH_USER_KEY] = result.user
            st.session_state[FLASH_KEY] = result.message
            st.switch_page("pages/products.py")
        except (ValidationError, DependencyError) as exc:
            errors = exc.messages
        except Exception:
            errors = [
                "Something went wrong while creating your account. Please try again."
            ]

    for message in errors:
        st.error(message)

    st.markdown(
        "<p class='password-hint'>Use at least 8 characters with uppercase, lowercase, a number, and a special character.</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p class='password-hint'>Shopping preferences will be automatically learned from your browsing, wishlist, cart activity and purchases.</p>",
        unsafe_allow_html=True,
    )
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    st.markdown(
        "<p class='helper-copy'>Already have an account? Jump back to the sign-in page.</p>",
        unsafe_allow_html=True,
    )
    render_login_navigation()


def render_login_navigation() -> None:
    try:
        st.page_link("pages/login.py", label="Go to Login")
    except Exception:
        st.caption("Open the Login page from the dashboard navigation to sign in.")


def get_authenticated_state() -> (
    tuple[dict[str, object] | None, dict[str, object] | None]
):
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
                radial-gradient(circle at bottom right, rgba(249, 115, 22, 0.18), transparent 28%),
                linear-gradient(135deg, #eef5f4 0%, #f8fafc 48%, #fff7ed 100%);
        }
        [data-testid="stHeader"] {
            background: rgba(0, 0, 0, 0);
        }
        [data-testid="stSidebar"] {
            display: none;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        .auth-card {
            margin-top: 4vh;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid rgba(15, 23, 42, 0.08);
            border-radius: 24px;
            padding: 2rem 2rem 1.5rem 2rem;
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
        .auth-title {
            margin: 1rem 0 0.35rem 0;
            color: #0f172a;
            font-size: 2.15rem;
            line-height: 1.05;
        }
        .auth-subtitle, .helper-copy, .password-hint, .signed-in-copy {
            color: #475569;
            font-size: 0.98rem;
            line-height: 1.65;
        }
        .password-hint {
            margin-top: 1rem;
        }
        .helper-link {
            text-align: right;
            padding-top: 0.45rem;
        }
        .helper-link a {
            color: #0f766e;
            font-weight: 600;
            text-decoration: none;
        }
        .divider {
            margin: 1.2rem 0 0.8rem 0;
            height: 1px;
            background: linear-gradient(90deg, rgba(15, 118, 110, 0), rgba(15, 118, 110, 0.18), rgba(15, 118, 110, 0));
        }
        .stButton > button, .stFormSubmitButton > button {
            border: none;
            border-radius: 999px;
            min-height: 3rem;
            font-weight: 700;
            background: linear-gradient(135deg, #0f766e 0%, #0ea5a4 100%);
            color: #ffffff;
            box-shadow: 0 16px 35px rgba(15, 118, 110, 0.28);
        }
        div[data-baseweb="input"] input {
            border-radius: 14px;
        }
        @media (max-width: 640px) {
            .auth-card {
                margin-top: 1vh;
                padding: 1.35rem;
                border-radius: 20px;
            }
            .auth-title {
                font-size: 1.8rem;
            }
            .helper-link {
                text-align: left;
                padding-top: 0;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


main()

import streamlit as st

from dashboard.components.authenticated_sidebar import (
    render_authenticated_sidebar,
    require_authenticated_user,
)


def _display_value(value: object) -> str:
    if value is None:
        return "Not set yet"

    text = str(value).strip()
    return text or "Not set yet"


st.set_page_config(
    page_title="Profile",
    layout="wide",
)

session_payload, user_payload = require_authenticated_user()
render_authenticated_sidebar(
    current_page="profile",
    user_payload=user_payload,
)

st.title("Your Profile")
st.caption("See your account details in one place.")


account_col, contact_col = st.columns(2)

with account_col:
    with st.container(border=True):
        st.subheader("Account")
        st.write(f"**Full Name:** {_display_value(user_payload.get('full_name'))}")
        st.write(f"**Email:** {_display_value(user_payload.get('email'))}")
        st.write(f"**User ID:** {_display_value(user_payload.get('user_id'))}")
        st.write(f"**Status:** {'Active' if user_payload.get('is_active') else 'Inactive'}")
        st.write(f"**Member Since:** {_display_value(user_payload.get('created_at'))}")
        st.write(
            f"**Remember Me:** {'Enabled' if session_payload.get('remember_me') else 'Standard Session'}"
        )

with contact_col:
    with st.container(border=True):
        st.subheader("Contact and Location")
        st.write(f"**Phone:** {_display_value(user_payload.get('phone'))}")
        st.write(f"**City:** {_display_value(user_payload.get('city'))}")
        st.write(f"**Country:** {_display_value(user_payload.get('country'))}")
        st.write(f"**Age Group:** {_display_value(user_payload.get('age_group'))}")
        st.write(f"**Gender:** {_display_value(user_payload.get('gender'))}")


with st.container(border=True):
    st.subheader("Preferences")

    preferred_categories = user_payload.get("preferred_categories")
    if isinstance(preferred_categories, list) and preferred_categories:
        categories_text = ", ".join(str(category) for category in preferred_categories)
    else:
        categories_text = "Not set yet"

    st.write(f"**Preferred Categories:** {categories_text}")
    st.write(
        f"**Price Sensitivity:** {_display_value(user_payload.get('price_sensitivity'))}"
    )
    st.caption("Profile editing can be added later when you want to capture more onboarding details.")

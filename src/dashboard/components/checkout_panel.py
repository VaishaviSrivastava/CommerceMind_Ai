from __future__ import annotations

from collections.abc import Mapping

import streamlit as st


PAYMENT_OPTIONS = [
    "Cash on Delivery",
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking",
]

CHECKOUT_ADDRESS_EXPANDED_KEY = "checkout_address_expanded"
CHECKOUT_FIELD_KEYS = {
    "full_name": "checkout_full_name",
    "phone": "checkout_phone",
    "address_line": "checkout_address_line",
    "city": "checkout_city",
    "state": "checkout_state",
    "postal_code": "checkout_postal_code",
    "country": "checkout_country",
    "payment_method": "checkout_payment_method",
}
CHECKOUT_STATE_KEYS = [
    CHECKOUT_ADDRESS_EXPANDED_KEY,
    "cart_checkout_address_expanded",
    *CHECKOUT_FIELD_KEYS.values(),
]


def render_checkout_panel(
    user_payload: Mapping[str, object],
    *,
    section_label: str = "Delivery Address",
    helper_text: str = "Delivery address and payment details will be saved with this order.",
) -> dict[str, str]:
    _initialize_checkout_state()

    checkout_details = get_checkout_details(user_payload)

    st.caption(helper_text)
    with st.container(border=True):
        st.write(section_label)
        preview_fields = [
            ("Full Name", checkout_details["shipping_full_name"]),
            ("Phone", checkout_details["shipping_phone"]),
            ("Address", checkout_details["shipping_address_line"]),
            ("City", checkout_details["shipping_city"]),
            ("State", checkout_details["shipping_state"]),
            ("Postal Code", checkout_details["shipping_postal_code"]),
            ("Country", checkout_details["shipping_country"]),
        ]
        visible_fields = [
            (label, value)
            for label, value in preview_fields
            if value
        ]
        if visible_fields:
            for label, value in visible_fields:
                st.write(f"**{label}:** {value}")
        else:
            st.caption("No delivery address added yet.")

        if st.button("Change Address", key="checkout_change_address"):
            st.session_state[CHECKOUT_ADDRESS_EXPANDED_KEY] = True
            st.rerun()

    with st.expander(
        "Add or Change Address",
        expanded=bool(st.session_state.get(CHECKOUT_ADDRESS_EXPANDED_KEY, True)),
    ):
        st.text_input(
            "Full Name",
            value=_string_value(user_payload.get("full_name")),
            key=CHECKOUT_FIELD_KEYS["full_name"],
        )
        st.text_input(
            "Phone Number",
            value=_string_value(user_payload.get("phone")),
            key=CHECKOUT_FIELD_KEYS["phone"],
        )
        st.text_area(
            "Address Line",
            value=checkout_details["shipping_address_line"],
            height=100,
            key=CHECKOUT_FIELD_KEYS["address_line"],
        )

        city_col, state_col = st.columns(2)
        with city_col:
            st.text_input(
                "City",
                value=_string_value(user_payload.get("city")),
                key=CHECKOUT_FIELD_KEYS["city"],
            )
        with state_col:
            st.text_input(
                "State",
                value=checkout_details["shipping_state"],
                key=CHECKOUT_FIELD_KEYS["state"],
            )

        postal_col, country_col = st.columns(2)
        with postal_col:
            st.text_input(
                "Postal Code",
                value="",
                key=CHECKOUT_FIELD_KEYS["postal_code"],
            )
        with country_col:
            st.text_input(
                "Country",
                value=_string_value(user_payload.get("country")),
                key=CHECKOUT_FIELD_KEYS["country"],
            )

        if st.button("Use This Address", key="checkout_save_address", use_container_width=True):
            st.session_state[CHECKOUT_ADDRESS_EXPANDED_KEY] = False
            st.rerun()

    selected_payment_method = st.selectbox(
        "Payment Option",
        options=PAYMENT_OPTIONS,
        key=CHECKOUT_FIELD_KEYS["payment_method"],
    )

    checkout_details = get_checkout_details(user_payload)
    checkout_details["payment_method"] = selected_payment_method
    return checkout_details


def get_checkout_details(user_payload: Mapping[str, object]) -> dict[str, str]:
    _initialize_checkout_state()
    return {
        "shipping_full_name": _resolve_checkout_value(
            CHECKOUT_FIELD_KEYS["full_name"],
            user_payload.get("full_name"),
        ),
        "shipping_phone": _resolve_checkout_value(
            CHECKOUT_FIELD_KEYS["phone"],
            user_payload.get("phone"),
        ),
        "shipping_address_line": _resolve_checkout_value(
            CHECKOUT_FIELD_KEYS["address_line"],
        ),
        "shipping_city": _resolve_checkout_value(
            CHECKOUT_FIELD_KEYS["city"],
            user_payload.get("city"),
        ),
        "shipping_state": _resolve_checkout_value(CHECKOUT_FIELD_KEYS["state"]),
        "shipping_postal_code": _resolve_checkout_value(CHECKOUT_FIELD_KEYS["postal_code"]),
        "shipping_country": _resolve_checkout_value(
            CHECKOUT_FIELD_KEYS["country"],
            user_payload.get("country"),
        ),
        "payment_method": _resolve_checkout_value(
            CHECKOUT_FIELD_KEYS["payment_method"],
            PAYMENT_OPTIONS[0],
        )
        or PAYMENT_OPTIONS[0],
    }


def _initialize_checkout_state() -> None:
    if "cart_checkout_address_expanded" in st.session_state:
        st.session_state[CHECKOUT_ADDRESS_EXPANDED_KEY] = bool(
            st.session_state.pop("cart_checkout_address_expanded")
        )
    st.session_state.setdefault(CHECKOUT_ADDRESS_EXPANDED_KEY, True)


def _resolve_checkout_value(session_key: str, fallback: object = None) -> str:
    current_value = st.session_state.get(session_key)
    if current_value is not None:
        cleaned_value = _string_value(current_value)
        if cleaned_value:
            return cleaned_value

    return _string_value(fallback)


def _string_value(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()

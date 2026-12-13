
import streamlit as st
from supabase import create_client


def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


def sign_up(email, password, full_name):
    client = get_supabase_client()
    return client.auth.sign_up({
        "email": email.strip(),
        "password": password,
        "options": {
            "data": {"full_name": full_name.strip()}
        },
    })


def sign_in(email, password):
    client = get_supabase_client()
    response = client.auth.sign_in_with_password({
        "email": email.strip(),
        "password": password,
    })

    if not response.user or not response.session:
        raise ValueError(
            "Login failed. Check your credentials and email confirmation."
        )

    return {
        "id": response.user.id,
        "email": response.user.email,
        "access_token": response.session.access_token,
        "refresh_token": response.session.refresh_token,
    }


def get_authenticated_client():
    auth = st.session_state.get("auth_user")

    if not auth:
        raise ValueError("Please log in first.")

    client = get_supabase_client()
    client.auth.set_session(
        auth["access_token"],
        auth["refresh_token"]
    )
    return client


def sign_out():
    keys_to_clear = [
        "auth_user",
        "farm_profile",
        "farm_history",
        "history_loaded",
        "current_result",
        "last_answer",
        "recognized_problem",
        "weather_data",
        "weather_answer",
    ]

    for key in keys_to_clear:
        st.session_state.pop(key, None)

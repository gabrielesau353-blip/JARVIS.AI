
"""JARVIS AI - Central Configuration System."""

import os
import streamlit as st


class JarvisSettings:

    app_name = "JARVIS AI"
    app_version = "1.0.0"

    default_model = "gemini-3.5-flash-lite"

    max_history_messages = 30
    max_response_tokens = 2048
    temperature = 0.4


def get_api_key():
    """Retrieve the Google API key securely."""

    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
        if not key:
            key = st.secrets.get("GOOGLE_API_KEY", "")
    except Exception:
        key = ""

    if not key:
        key = os.getenv("GEMINI_API_KEY", "")

    if not key:
        key = os.getenv("GOOGLE_API_KEY", "")

    if not key:
        raise RuntimeError(
            "Missing GEMINI_API_KEY. "
            "Configure it in Streamlit Secrets."
        )

    return str(key).strip()


settings = JarvisSettings()

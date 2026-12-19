"""JARVIS AI - Central Configuration System."""

import os


class JarvisSettings:

    app_name = "JARVIS AI"
    app_version = "1.0.0"

    default_model = "gemini-3.5-flash-lite"

    max_history_messages = 30
    max_response_tokens = 2048
    temperature = 0.4


def get_api_key():
    """Retrieve the Google API key securely."""

    # First: environment variables.
    key = os.getenv("GEMINI_API_KEY", "").strip()

    if not key:
        key = os.getenv("GOOGLE_API_KEY", "").strip()

    # Second: Streamlit Secrets, when available.
    if not key:
        try:
            import streamlit as st

            key = str(
                st.secrets.get("GEMINI_API_KEY", "")
            ).strip()

            if not key:
                key = str(
                    st.secrets.get("GOOGLE_API_KEY", "")
                ).strip()

        except Exception:
            key = ""

    if not key:
        raise RuntimeError(
            "Missing Google API key. Configure "
            "GEMINI_API_KEY as an environment variable "
            "or in Streamlit Secrets."
        )

    return key


settings = JarvisSettings()

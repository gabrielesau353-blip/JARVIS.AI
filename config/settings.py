
"""JARVIS AI - Central Configuration System."""

import os
import streamlit as st
from pydantic import BaseModel, Field


class JarvisSettings(BaseModel):

    app_name: str = "JARVIS AI"
    app_version: str = "1.0.0"

    default_model: str = "gemini-3.5-flash-lite"

    max_history_messages: int = Field(
        default=30,
        ge=2
    )

    max_response_tokens: int = Field(
        default=2048,
        ge=128
    )

    temperature: float = Field(
        default=0.4,
        ge=0.0,
        le=2.0
    )


def get_api_key() -> str:
    """Securely retrieve the Google API key."""

    try:
        key = st.secrets.get("GOOGLE_API_KEY", "")
    except Exception:
        key = os.getenv("GOOGLE_API_KEY", "")

    if not key:
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. "
            "Configure it in Streamlit Secrets."
        )

    return str(key).strip()


settings = JarvisSettings()

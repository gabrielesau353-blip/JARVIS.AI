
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
    """Retrieve the Gemini API key securely."""

    key = ""

    for key_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        try:
            key = st.secrets.get(key_name, "")
        except Exception:
            key = os.getenv(key_name, "")

        if key:
            break

    if not key:
        raise RuntimeError(
            "Gemini API key is missing. "
            "Configure GEMINI_API_KEY in Streamlit Secrets."
        )

    return str(key).strip()


settings = JarvisSettings()

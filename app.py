
"""JARVIS AI - Main Application."""

import streamlit as st

from config.settings import settings
from core.orchestrator import JarvisOrchestrator


st.set_page_config(
    page_title="JARVIS AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = None

    if "initialization_error" not in st.session_state:
        st.session_state.initialization_error = None


def initialize_jarvis():
    if st.session_state.orchestrator is None:
        try:
            st.session_state.orchestrator = JarvisOrchestrator()
            st.session_state.initialization_error = None
        except Exception as error:
            st.session_state.initialization_error = str(error)


def render_sidebar():
    with st.sidebar:
        st.title("🤖 JARVIS AI")
        st.caption("Advanced Personal Intelligence")

        st.divider()

        st.subheader("System status")

        if st.session_state.orchestrator:
            st.success("Intelligence engine initialized")
        else:
            st.warning("Intelligence engine unavailable")

        st.caption(f"Version {settings.app_version}")
        st.caption(f"Model: {settings.default_model}")

        st.divider()

        if st.button("New conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        st.subheader("Conversation")

        st.write(
            f"Messages: {len(st.session_state.messages)}"
        )

        st.divider()

        st.caption("JARVIS AI | Powered by Google Gemini")


def render_header():
    st.title("JARVIS AI")
    st.markdown(
        "### Your intelligent personal assistant"
    )

    st.caption(
        "Academic support · Analysis · Mathematics · Planning"
    )

    st.divider()


def render_chat():
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def process_user_message(prompt):
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    history = []

    for message in st.session_state.messages[:-1]:
        history.append({
            "role": message["role"],
            "parts": [{"text": message["content"]}]
        })

    try:
        with st.chat_message("assistant"):
            with st.spinner("JARVIS is analyzing your request..."):
                response = (
                    st.session_state.orchestrator.process_message(
                        prompt,
                        history=history
                    )
                )

            st.markdown(response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

    except Exception as error:
        error_message = (
            "JARVIS encountered a technical problem. "
            "Please verify the API configuration and try again."
        )

        with st.chat_message("assistant"):
            st.error(error_message)

        st.session_state.messages.append({
            "role": "assistant",
            "content": error_message
        })

        st.session_state.last_error = str(error)


def main():
    initialize_session()
    initialize_jarvis()

    render_sidebar()
    render_header()

    if st.session_state.initialization_error:
        st.error(
            "JARVIS could not initialize. "
            "Check your Google API key and configuration."
        )

        st.stop()

    render_chat()

    prompt = st.chat_input(
        "Ask JARVIS anything..."
    )

    if prompt:
        process_user_message(prompt)


if __name__ == "__main__":
    main()
      

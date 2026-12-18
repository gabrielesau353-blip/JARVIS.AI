
"""JARVIS AI - Main Application."""

import streamlit as st
import traceback

from config.settings import settings
from core.orchestrator import JarvisOrchestrator


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="JARVIS AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# SESSION INITIALIZATION
# --------------------------------------------------

def initialize_session():

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = None

    if "initialization_error" not in st.session_state:
        st.session_state.initialization_error = None

    if "artifacts" not in st.session_state:
        st.session_state.artifacts = []

    if "last_error" not in st.session_state:
        st.session_state.last_error = None


# --------------------------------------------------
# JARVIS INITIALIZATION
# --------------------------------------------------

def initialize_jarvis():

    if st.session_state.orchestrator is None:

        try:
            st.session_state.orchestrator = JarvisOrchestrator()
            st.session_state.initialization_error = None

        except Exception as error:
            st.session_state.initialization_error = str(error)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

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

        st.caption(f"Version: {settings.app_version}")
        st.caption(f"Model: {settings.default_model}")

        st.divider()

        if st.button("New conversation", use_container_width=True):

            st.session_state.messages = []
            st.session_state.artifacts = []
            st.session_state.last_error = None

            st.rerun()

        st.subheader("Conversation")

        st.write(f"Messages: {len(st.session_state.messages)}")

        st.write(
            f"Generated projects: {len(st.session_state.artifacts)}"
        )

        st.divider()

        st.caption("JARVIS AI | Powered by Google Gemini")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

def render_header():

    st.title("JARVIS AI")

    st.markdown("### Your intelligent personal assistant")

    st.caption(
        "Academic support · Analysis · Mathematics · "
        "Programming · Project creation"
    )

    st.divider()


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

def render_chat():

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])


# --------------------------------------------------
# GENERATED FILE DOWNLOADS
# --------------------------------------------------

def render_artifacts():

    artifacts = st.session_state.get("artifacts", [])

    if not artifacts:
        return

    st.divider()

    st.subheader("📦 Files created by JARVIS")

    for index, artifact in enumerate(artifacts):

        if "data" not in artifact:
            continue

        filename = artifact.get("filename", "project.zip")

        st.download_button(
            label=f"⬇️ Download {filename}",
            data=artifact["data"],
            file_name=filename,
            mime="application/zip",
            key=f"download_project_{index}_{filename}",
            use_container_width=True
        )

        if "file_count" in artifact:

            st.caption(
                f"Project contains {artifact['file_count']} files."
            )


# --------------------------------------------------
# PROCESS USER MESSAGE
# --------------------------------------------------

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

        # Save assistant response.
        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        # Save generated project files for downloading.
        st.session_state.artifacts = list(
            st.session_state.orchestrator.last_artifacts
        )

        st.session_state.last_error = None

    except Exception as error:

        st.session_state.last_error = str(error)

        with st.chat_message("assistant"):

            st.error("JARVIS encountered an error.")

            st.markdown("**Technical details:**")

            st.code(str(error))

            with st.expander("Full error information"):

                st.code(traceback.format_exc())


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

def main():

    initialize_session()

    initialize_jarvis()

    render_sidebar()

    render_header()

    # Stop if the AI engine could not initialize.
    if st.session_state.initialization_error:

        st.error("JARVIS could not initialize.")

        st.markdown("**Initialization error:**")

        st.code(st.session_state.initialization_error)

        st.stop()

    # Display existing conversation.
    render_chat()

    # Display previously generated downloads.
    render_artifacts()

    # Chat input.
    prompt = st.chat_input(
        "Ask JARVIS anything..."
    )

    if prompt:

        process_user_message(prompt)

        # Display downloads immediately after creation.
        render_artifacts()


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    main()
        

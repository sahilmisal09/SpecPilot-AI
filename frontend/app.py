import streamlit as st
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.services.api_client import APIClient

from frontend.services.api_client import APIClient
from frontend.components.auth import render_authentication
from frontend.components.chat import render_documentation_chat
from frontend.components.endpoint_explorer import render_endpoint_explorer
from frontend.components.agent_assistant import render_agent_assistant
from frontend.components.conversation_history import render_conversation_history
from frontend.components.specifications import render_specifications


st.set_page_config(
    page_title="SpecPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


def initialize_session():
    if "api_client" not in st.session_state:
        st.session_state.api_client = APIClient()

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if "user_email" not in st.session_state:
        st.session_state.user_email = ""


def render_dashboard():
    client = st.session_state.api_client

    with st.sidebar:
        st.title("🚀 SpecPilot AI")
        st.caption("AI-Powered Developer Assistant")
        st.divider()

        st.write(f"Logged in as **{st.session_state.user_email}**")

        page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Documentation Chat",
                "API Specifications",
                "API Endpoint Explorer",
                "Agent Assistant",
                "Conversation History",
            ],
        )

        st.divider()

        if st.button("Logout", use_container_width=True):
            client.logout()
            st.session_state.authenticated = False
            st.session_state.user_email = ""
            st.rerun()

    if page == "Dashboard":
        st.title("Welcome to SpecPilot AI")
        st.write("Your intelligent API documentation and developer assistant.")

        col1, col2, col3 = st.columns(3)
        col1.metric("AI Assistant", "Available")
        col2.metric("RAG System", "Integrated")
        col3.metric("Database", "PostgreSQL")

        st.subheader("What can you do?")
        st.markdown(
            """
            - **API Specifications:** Upload and index OpenAPI files.\n            - **Documentation Chat:** Ask questions about API documentation.
            - **API Endpoint Explorer:** Discover available API endpoints.
            - **Agent Assistant:** Generate Python code and analyze API errors.
            - **Conversation History:** Access your saved conversations.
            """
        )

    elif page == "Documentation Chat":
        render_documentation_chat(client)

    elif page == "API Specifications":
        render_specifications(client)

    elif page == "API Endpoint Explorer":
        render_endpoint_explorer(client)

    elif page == "Agent Assistant":
        render_agent_assistant(client)

    elif page == "Conversation History":
        render_conversation_history(client)


def main():
    initialize_session()

    if not st.session_state.authenticated:
        render_authentication(st.session_state.api_client)
    else:
        render_dashboard()


if __name__ == "__main__":
    main()

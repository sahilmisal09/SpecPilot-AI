import streamlit as st


def render_agent_assistant(client):
    st.title("Agent Assistant")
    st.caption("LangGraph-powered AI assistant with specialized developer tools.")

    if "agent_conversation_id" not in st.session_state:
        st.session_state.agent_conversation_id = None

    if "agent_messages" not in st.session_state:
        st.session_state.agent_messages = []

    col1, col2 = st.columns([5, 1])

    with col2:
        if st.button("New Chat", key="agent_new_chat", use_container_width=True):
            st.session_state.agent_conversation_id = None
            st.session_state.agent_messages = []
            st.rerun()

    with st.expander("Available AI Tools"):
        st.markdown(
            """
            - **Documentation Search:** Find relevant API documentation.
            - **Endpoint Explorer:** Discover matching API endpoints.
            - **Python Code Generator:** Generate Python API integration code.
            - **API Error Analyzer:** Understand API errors and troubleshooting steps.
            """
        )

    for message in st.session_state.agent_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("selected_tool"):
                st.caption(f"Selected tool: {message['selected_tool']}")

    query = st.chat_input(
        "Ask the Agent to search docs, generate code, or analyze an API error..."
    )

    if query:
        st.session_state.agent_messages.append(
            {"role": "user", "content": query}
        )

        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Agent is selecting and executing a tool..."):
                try:
                    response = client.run_agent(
                        query=query,
                        conversation_id=st.session_state.agent_conversation_id,
                    )

                    answer = response.get(
                        "answer",
                        "The agent did not return an answer.",
                    )

                    selected_tool = response.get("selected_tool", "")

                    st.session_state.agent_conversation_id = response.get(
                        "conversation_id",
                        st.session_state.agent_conversation_id,
                    )

                    st.markdown(answer)

                    if selected_tool:
                        st.caption(f"Selected tool: {selected_tool}")

                    st.session_state.agent_messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "selected_tool": selected_tool,
                        }
                    )

                except Exception:
                    st.error(
                        "Agent request failed. Please check the backend "
                        "server and try again."
                    )

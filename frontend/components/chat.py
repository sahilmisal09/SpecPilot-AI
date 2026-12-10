import streamlit as st


def render_documentation_chat(client):
    st.title("Documentation Chat")
    st.caption("Ask questions about your API documentation using RAG.")

    if "chat_conversation_id" not in st.session_state:
        st.session_state.chat_conversation_id = None

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    specification_options = {None: "Sample API Documentation"}

    try:
        specification_data = client.get_specifications()
        for item in specification_data.get("specifications", []):
            specification_options[item["id"]] = (
                f'{item["filename"]} ({item["endpoint_count"]} endpoints)'
            )
    except Exception as exc:
        st.warning(f"Could not load uploaded specifications: {exc}")

    selected_specification_id = st.selectbox(
        "Documentation source",
        options=list(specification_options.keys()),
        format_func=lambda value: specification_options[value],
        key="chat_specification_id",
    )

    col1, col2 = st.columns([5, 1])

    with col2:
        if st.button("New Chat", use_container_width=True):
            st.session_state.chat_conversation_id = None
            st.session_state.chat_messages = []
            st.rerun()

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("sources"):
                with st.expander("Sources"):
                    for source in message["sources"]:
                        st.json(source)

    query = st.chat_input("Ask a question about your API...")

    if query:
        st.session_state.chat_messages.append(
            {"role": "user", "content": query}
        )

        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Searching documentation and generating answer..."):
                try:
                    response = client.ask(
                        query=query,
                        conversation_id=st.session_state.chat_conversation_id,
                        specification_id=selected_specification_id,
                    )

                    answer = response.get(
                        "answer",
                        "No answer was returned by the API.",
                    )

                    st.session_state.chat_conversation_id = response.get(
                        "conversation_id",
                        st.session_state.chat_conversation_id,
                    )

                    st.markdown(answer)

                    sources = response.get("sources", [])

                    if sources:
                        with st.expander("Sources"):
                            for source in sources:
                                st.json(source)

                    st.session_state.chat_messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources,
                        }
                    )

                except Exception:
                    st.error(
                        "Unable to get an answer. Please check the backend "
                        "server and try again."
                    )

import streamlit as st


def render_conversation_history(client):
    st.title("Conversation History")
    st.caption("View your previously saved AI conversations.")

    try:
        conversations = client.get_conversations()

        if not conversations:
            st.info("No conversations found. Start a new chat first.")
            return

        if isinstance(conversations, dict):
            conversations = conversations.get("conversations", [])

        if not conversations:
            st.info("No conversations found. Start a new chat first.")
            return

        st.subheader(f"Your Conversations ({len(conversations)})")

        conversation_options = {
            f"{item.get('title') or 'Untitled Conversation'} "
            f"({item.get('created_at', 'Date unavailable')})": item.get("id")
            for item in conversations
        }

        selected_label = st.selectbox(
            "Select a conversation",
            list(conversation_options.keys()),
        )

        selected_id = conversation_options[selected_label]

        if selected_id is None:
            st.warning("This conversation does not have a valid ID.")
            return

        st.divider()
        st.subheader("Messages")

        messages = client.get_messages(selected_id)

        if isinstance(messages, dict):
            messages = messages.get("messages", [])

        if not messages:
            st.info("No messages found in this conversation.")
            return

        for message in messages:
            role = message.get("role", "assistant")
            content = message.get("content", "")

            display_role = "assistant" if role == "assistant" else "user"

            with st.chat_message(display_role):
                st.markdown(content)

    except Exception:
        st.error(
            "Unable to load conversation history. "
            "Please check your connection and try again."
        )

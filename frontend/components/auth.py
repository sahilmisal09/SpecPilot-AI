import streamlit as st
from frontend.services.api_client import APIClient


def render_authentication(client: APIClient):
    st.title("Welcome to SpecPilot AI")
    st.caption("Your AI-powered API Documentation Assistant")

    login_tab, register_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input(
                "Password",
                type="password",
                key="login_password",
            )
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            if not email.strip() or not password:
                st.error("Please enter your email and password.")
            else:
                try:
                    client.login(email.strip(), password)
                    st.session_state.authenticated = True
                    st.session_state.user_email = email.strip()
                    st.success("Login successful!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Login failed: {exc}")

    with register_tab:
        with st.form("register_form"):
            email = st.text_input("Email", key="register_email")
            password = st.text_input(
                "Password",
                type="password",
                key="register_password",
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
            )
            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True,
            )

        if submitted:
            if not email.strip() or not password:
                st.error("Please complete all fields.")
            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    client.register(email.strip(), password)
                    st.success("Account created! Please login.")
                except Exception as exc:
                    st.error(f"Registration failed: {exc}")

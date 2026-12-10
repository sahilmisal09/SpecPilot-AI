import streamlit as st


def render_endpoint_explorer(client):
    st.title("API Endpoint Explorer")
    st.caption("Explore and filter available API endpoints.")

    try:
        response = client.get_endpoints()
        endpoints = response.get("endpoints", [])

        if not endpoints:
            st.info("No API endpoints found.")
            return

        st.subheader("Endpoint Overview")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Endpoints", len(endpoints))
        col2.metric(
            "GET Endpoints",
            sum(1 for item in endpoints if item.get("method") == "GET"),
        )
        col3.metric(
            "POST Endpoints",
            sum(1 for item in endpoints if item.get("method") == "POST"),
        )

        st.divider()

        available_methods = sorted(
            {item.get("method", "UNKNOWN") for item in endpoints}
        )

        selected_method = st.selectbox(
            "Filter by HTTP Method",
            ["ALL"] + available_methods,
        )

        search_query = st.text_input(
            "Search Endpoints",
            placeholder="Search by path, summary or operation ID...",
        ).strip().lower()

        filtered_endpoints = []

        for endpoint in endpoints:
            if (
                selected_method != "ALL"
                and endpoint.get("method") != selected_method
            ):
                continue

            searchable_text = " ".join(
                [
                    str(endpoint.get("path", "")),
                    str(endpoint.get("summary", "")),
                    str(endpoint.get("operation_id", "")),
                ]
            ).lower()

            if search_query and search_query not in searchable_text:
                continue

            filtered_endpoints.append(endpoint)

        st.write(f"Showing {len(filtered_endpoints)} endpoints")

        for index, endpoint in enumerate(filtered_endpoints):
            method = endpoint.get("method", "UNKNOWN")
            path = endpoint.get("path", "Unknown path")
            summary = endpoint.get("summary", "No summary available")

            with st.expander(f"{method}  {path}"):
                st.write(f"**Summary:** {summary}")
                st.write(
                    f"**Operation ID:** "
                    f"{endpoint.get('operation_id') or 'Not specified'}"
                )

                tags = endpoint.get("tags", [])
                st.write(f"**Tags:** {', '.join(tags) if tags else 'None'}")

                st.write("**Full Endpoint Details**")
                st.json(endpoint)

    except Exception:
        st.error(
            "Unable to load API endpoints. Please check the backend server."
        )

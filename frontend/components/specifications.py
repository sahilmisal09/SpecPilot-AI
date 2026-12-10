import streamlit as st


def render_specifications(client):
    st.title("API Specifications")
    st.caption("Upload and manage your OpenAPI documentation.")

    st.subheader("Upload OpenAPI Specification")
    uploaded_file = st.file_uploader(
        "Choose a JSON or YAML file",
        type=["json", "yaml", "yml"],
        help="Maximum supported file size: 5 MB.",
    )

    if st.button(
        "Upload and Index",
        type="primary",
        disabled=uploaded_file is None,
    ):
        try:
            with st.spinner("Validating and indexing API endpoints..."):
                result = client.upload_specification(uploaded_file)

            st.success(result.get("message", "Upload successful."))
            st.write(f"**File:** {result.get('filename')}")
            st.write(f"**Endpoints indexed:** {result.get('endpoint_count')}")
            st.rerun()

        except Exception as exc:
            st.error(f"Upload failed: {exc}")

    st.divider()
    st.subheader("Your Uploaded Specifications")

    try:
        result = client.get_specifications()
        specifications = result.get("specifications", [])

        if not specifications:
            st.info("No specifications uploaded yet.")
            return

        st.metric("Total Specifications", result.get("count", len(specifications)))

        for item in specifications:
            with st.expander(item["filename"]):
                st.write(f"**OpenAPI version:** {item['openapi_version']}")
                st.write(f"**Endpoints:** {item['endpoint_count']}")
                st.write(f"**Uploaded:** {item['created_at']}")
                st.code(item["id"], language="text")

    except Exception as exc:
        st.error(f"Unable to load specifications: {exc}")

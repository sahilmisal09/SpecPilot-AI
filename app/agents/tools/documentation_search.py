from langchain_core.tools import tool


def create_documentation_search_tool(retriever):
    @tool
    def documentation_search(query: str) -> str:
        """Search indexed API documentation for relevant information."""
        if not query or not query.strip():
            return "Please provide a valid documentation search query."
        try:
            results = retriever.retrieve(query=query, top_k=5)
            if not results:
                return "No relevant documentation found."
            formatted = []
            for index, item in enumerate(results, start=1):
                content = item.get("content", "")
                metadata = item.get("metadata", {}) or {}
                if content:
                    formatted.append(
                        "[Result " + str(index) + "]\n"
                        + "Content: " + content + "\n"
                        + "Metadata: " + str(metadata)
                    )
            return "\n\n".join(formatted) if formatted else "No relevant documentation found."
        except Exception as exc:
            return "Documentation search failed: " + str(exc)
    return documentation_search

from langchain_core.tools import tool


def create_api_error_analyzer_tool(llm_provider, retriever):
    @tool
    def api_error_analyzer(error_message: str) -> str:
        """Analyze an API error using relevant documentation and suggest troubleshooting steps."""
        if not error_message or not error_message.strip():
            return "Please provide an API error message."
        try:
            results = retriever.retrieve(query=error_message, top_k=5)
            if not results:
                return "Cannot reliably analyze this error: no relevant API documentation found."
            context = "\n\n".join(
                item.get("content", "") for item in results if item.get("content")
            )
            if not context.strip():
                return "Cannot reliably analyze this error: documentation context is empty."
            prompt = (
                "You are SpecPilot AI, an API error analysis assistant.\n"
                "Analyze the supplied error using only the documentation context.\n"
                "Separate documented facts from possible explanations.\n"
                "Do not invent API behavior or claim certainty without evidence.\n"
                "Suggest safe, practical troubleshooting steps.\n\n"
                "Documentation Context:\n" + context + "\n\n"
                "API Error:\n" + error_message + "\n\n"
                "Provide: likely cause, supporting documentation, and troubleshooting steps."
            )
            return llm_provider.generate(prompt)
        except Exception as exc:
            return "API error analysis failed: " + str(exc)
    return api_error_analyzer

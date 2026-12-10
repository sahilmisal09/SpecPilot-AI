from langchain_core.tools import tool


def create_python_code_generator_tool(llm_provider, retriever):
    @tool
    def python_code_generator(request: str) -> str:
        """Generate Python API client code using relevant API documentation. Never execute generated code."""
        if not request or not request.strip():
            return "Please provide a code generation request."
        try:
            results = retriever.retrieve(query=request, top_k=5)
            if not results:
                return "Cannot generate reliable API code: no relevant documentation found."
            context = "\n\n".join(
                item.get("content", "") for item in results if item.get("content")
            )
            if not context.strip():
                return "Cannot generate reliable API code: documentation context is empty."
            prompt = (
                "You are a Python API client code generator.\n"
                "Generate clear, maintainable Python code using only the supplied API documentation.\n"
                "Do not invent endpoints, parameters, authentication methods, or response fields.\n"
                "If required details are missing, clearly identify them.\n"
                "Never claim that generated code was executed or tested.\n\n"
                "API Documentation:\n" + context + "\n\n"
                "User Request:\n" + request + "\n\n"
                "Return Python code with a short explanation."
            )
            return llm_provider.generate(prompt)
        except Exception as exc:
            return "Python code generation failed: " + str(exc)
    return python_code_generator

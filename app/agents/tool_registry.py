from app.agents.tools.documentation_search import create_documentation_search_tool
from app.agents.tools.endpoint_explorer import create_endpoint_explorer_tool
from app.agents.tools.python_code_generator import create_python_code_generator_tool
from app.agents.tools.api_error_analyzer import create_api_error_analyzer_tool


def create_agent_tools(retriever, llm_provider, endpoints):
    """Create and return all SpecPilot AI agent tools."""
    return [
        create_documentation_search_tool(retriever),
        create_endpoint_explorer_tool(endpoints),
        create_python_code_generator_tool(llm_provider, retriever),
        create_api_error_analyzer_tool(llm_provider, retriever),
    ]

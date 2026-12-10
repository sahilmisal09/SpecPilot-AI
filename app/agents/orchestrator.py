from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.agents.tool_registry import create_agent_tools


class AgentState(TypedDict, total=False):
    query: str
    method: str
    selected_tool: str
    tool_result: str
    answer: str


def create_agent_orchestrator(retriever, llm_provider, endpoints):
    """Build a LangGraph workflow with four controlled SpecPilot AI tools."""
    tools = create_agent_tools(retriever, llm_provider, endpoints)
    tools_by_name = {item.name: item for item in tools}

    def route_request(state: AgentState) -> dict:
        query = state.get("query", "").strip()
        if not query:
            return {"selected_tool": "invalid"}

        descriptions = "\n".join(
            item.name + ": " + item.description for item in tools
        )
        prompt = (
            "You are a request router for SpecPilot AI.\n"
            "Choose exactly ONE tool from the available tools.\n"
            "Return only its exact tool name, without explanation.\n\n"
            "Available tools:\n" + descriptions + "\n\n"
            "User request: " + query + "\n\n"
            "Tool name:"
        )
        try:
            raw_choice = llm_provider.generate(prompt)
            if isinstance(raw_choice, str) and raw_choice.strip():
                choice = raw_choice.strip().splitlines()[0].strip().lower().replace(chr(96), "")
            else:
                choice = "invalid"
        except Exception:
            choice = "invalid"
        if choice not in tools_by_name:
            choice = "invalid"
        return {"selected_tool": choice}

    def execute_tool(tool_name: str, argument_name: str):
        def node(state: AgentState) -> dict:
            query = state.get("query", "").strip()
            result = tools_by_name[tool_name].invoke({argument_name: query})
            return {"tool_result": str(result), "answer": str(result)}
        return node

    def endpoint_explorer_node(state: AgentState) -> dict:
        query = state.get("query", "").strip()
        method = state.get("method", "").strip()
        result = tools_by_name["endpoint_explorer"].invoke({"query": query, "method": method})
        return {"tool_result": str(result), "answer": str(result)}

    def invalid_request(state: AgentState) -> dict:
        return {
            "answer": "I could not determine the appropriate tool. Please clarify whether you want to search documentation, explore an endpoint, generate Python code, or analyze an API error."
        }

    def select_route(state: AgentState) -> str:
        return state.get("selected_tool", "invalid")

    graph = StateGraph(AgentState)
    graph.add_node("router", route_request)
    graph.add_node("documentation_search", execute_tool("documentation_search", "query"))
    graph.add_node("endpoint_explorer", endpoint_explorer_node)
    graph.add_node("python_code_generator", execute_tool("python_code_generator", "request"))
    graph.add_node("api_error_analyzer", execute_tool("api_error_analyzer", "error_message"))
    graph.add_node("invalid_request", invalid_request)

    graph.add_edge(START, "router")
    graph.add_conditional_edges(
        "router",
        select_route,
        {
            "documentation_search": "documentation_search",
            "endpoint_explorer": "endpoint_explorer",
            "python_code_generator": "python_code_generator",
            "api_error_analyzer": "api_error_analyzer",
            "invalid": "invalid_request",
        },
    )

    for node_name in tools_by_name:
        graph.add_edge(node_name, END)
    graph.add_edge("invalid_request", END)

    return graph.compile()

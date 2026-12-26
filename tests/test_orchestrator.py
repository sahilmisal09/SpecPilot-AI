import json
import pytest

from app.agents.orchestrator import create_agent_orchestrator


class FakeRetriever:
    def retrieve(self, query, top_k=5):
        return []


class FakeLLM:
    def __init__(
        self,
        router_response="endpoint_explorer",
        synthesis_response="Test answer",
        error=False,
    ):
        self.router_response = router_response
        self.synthesis_response = synthesis_response
        self.error = error

    def generate(self, prompt):
        if self.error:
            raise RuntimeError("Simulated Gemini API error")

        if "Final answer:" in prompt:
            return self.synthesis_response

        return self.router_response


def build_graph(
    response="Test answer",
    endpoints=None,
    error=False,
    router_response="endpoint_explorer",
):
    return create_agent_orchestrator(
        FakeRetriever(),
        FakeLLM(
            router_response=router_response,
            synthesis_response=response,
            error=error,
        ),
        endpoints or [],
    )


def test_get_method_filtering():
    endpoints = [
        {"method": "GET", "path": "/users", "summary": "Get users"},
        {"method": "POST", "path": "/users", "summary": "Create user"},
        {"method": "GET", "path": "/users/{id}", "summary": "Get user"},
    ]

    result = build_graph(
        response="Get users endpoint found.",
        endpoints=endpoints,
    ).invoke({"query": "users", "method": "GET"})

    tool_results = json.loads(result["tool_result"])

    assert result["selected_tool"] == "endpoint_explorer"
    assert all(item["method"] == "GET" for item in tool_results)
    assert len(tool_results) == 2
    assert result["answer"] == "Get users endpoint found."


def test_post_method_filtering():
    endpoints = [
        {"method": "GET", "path": "/users", "summary": "Get users"},
        {"method": "POST", "path": "/users", "summary": "Create user"},
    ]

    result = build_graph(
        response="Create user endpoint found.",
        endpoints=endpoints,
    ).invoke({"query": "users", "method": "POST"})

    tool_results = json.loads(result["tool_result"])

    assert result["selected_tool"] == "endpoint_explorer"
    assert all(item["method"] == "POST" for item in tool_results)
    assert len(tool_results) == 1
    assert result["answer"] == "Create user endpoint found."


@pytest.mark.parametrize("response", ["", "unknown_tool"])
def test_invalid_router_response(response):
    result = build_graph(
        router_response=response
    ).invoke({"query": "test request"})

    assert result["selected_tool"] == "invalid"
    assert "could not determine" in result["answer"].lower()


def test_llm_exception_handling():
    result = build_graph(error=True).invoke({
        "query": "test request"
    })

    assert result["selected_tool"] == "invalid"


def test_empty_query():
    result = build_graph().invoke({"query": ""})

    assert result["selected_tool"] == "invalid"
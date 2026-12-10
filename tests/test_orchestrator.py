import pytest
from app.agents.orchestrator import create_agent_orchestrator


class FakeRetriever:
    def retrieve(self, query, top_k=5):
        return []


class FakeLLM:
    def __init__(self, response=None, error=False):
        self.response = response
        self.error = error

    def generate(self, prompt):
        if self.error:
            raise RuntimeError("Simulated Gemini API error")
        return self.response


def build_graph(response="endpoint_explorer", endpoints=None, error=False):
    return create_agent_orchestrator(
        FakeRetriever(),
        FakeLLM(response=response, error=error),
        endpoints or []
    )


def test_get_method_filtering():
    endpoints = [
        {"method": "GET", "path": "/users", "summary": "Get users"},
        {"method": "POST", "path": "/users", "summary": "Create user"},
        {"method": "GET", "path": "/users/{id}", "summary": "Get user"}
    ]
    result = build_graph(endpoints=endpoints).invoke({"query": "users", "method": "GET"})
    assert "Get users" in result["answer"]
    assert "Create user" not in result["answer"]


def test_post_method_filtering():
    endpoints = [
        {"method": "GET", "path": "/users", "summary": "Get users"},
        {"method": "POST", "path": "/users", "summary": "Create user"}
    ]
    result = build_graph(endpoints=endpoints).invoke({"query": "users", "method": "POST"})
    assert "Create user" in result["answer"]
    assert "Get users" not in result["answer"]


@pytest.mark.parametrize("response", ["", "unknown_tool"])
def test_invalid_router_response(response):
    result = build_graph(response=response).invoke({"query": "test request"})
    assert result["selected_tool"] == "invalid"
    assert "could not determine" in result["answer"].lower()


def test_llm_exception_handling():
    result = build_graph(error=True).invoke({"query": "test request"})
    assert result["selected_tool"] == "invalid"


def test_empty_query():
    result = build_graph().invoke({"query": ""})
    assert result["selected_tool"] == "invalid"

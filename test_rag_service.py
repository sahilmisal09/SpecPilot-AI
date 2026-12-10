from app.services.rag_service import RAGService

class FakeRetriever:
    def retrieve(self, query, top_k=3, where=None):
        assert query == "How do I get users?"
        assert top_k == 5
        return [{"id": "doc-1", "content": "GET /users returns a list of users.", "metadata": {"source": "users.yaml"}, "distance": 0.1}]

class FakeContextBuilder:
    def build(self, query, retrieved_docs):
        assert len(retrieved_docs) == 1
        return {"query": query, "context": "[Source 1]\nGET /users returns a list of users.", "sources": [{"id": "doc-1", "metadata": {"source": "users.yaml"}, "distance": 0.1}]}

class FakeLLM:
    def generate(self, prompt):
        assert "GET /users" in prompt
        assert "How do I get users?" in prompt
        return "Use GET /users to retrieve the list of users."

service = RAGService(FakeRetriever(), FakeContextBuilder(), FakeLLM())
result = service.answer("How do I get users?")
assert "GET /users" in result["answer"]
assert len(result["sources"]) == 1
print("RAG Service integration test passed!")
print("Answer:", result["answer"])
print("Sources:", len(result["sources"]))

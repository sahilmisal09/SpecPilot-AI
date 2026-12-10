from app.rag.context_builder import RAGContextBuilder

builder = RAGContextBuilder()
documents = [
    {"id": "doc1", "content": "GET /users returns a list of users", "metadata": {"source": "api_docs"}, "distance": 0.12},
    {"id": "doc2", "content": "POST /users creates a new user", "metadata": {"source": "api_docs"}, "distance": 0.25}
]
result = builder.build("How can I get users?", documents)

assert result["query"] == "How can I get users?"
assert "GET /users" in result["context"]
assert "POST /users" in result["context"]
assert len(result["sources"]) == 2
assert result["sources"][0]["id"] == "doc1"

print("RAG Context Builder tests passed!")
print("Sources included:", len(result["sources"]))
print("Generated context:\n", result["context"])

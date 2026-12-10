class RAGContextBuilder:
    def build(self, query: str, retrieved_docs: list[dict]) -> dict:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string")
        context_parts = []
        sources = []
        for index, doc in enumerate(retrieved_docs, start=1):
            content = doc.get("content", "")
            if not content:
                continue
            context_parts.append(f"[Source {index}]\n{content}")
            sources.append({"id": doc.get("id"), "metadata": doc.get("metadata"), "distance": doc.get("distance")})
        return {"query": query, "context": "\n\n".join(context_parts), "sources": sources}

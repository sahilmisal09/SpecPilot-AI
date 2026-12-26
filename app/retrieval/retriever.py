
class Retriever:
    def __init__(self, embedding_generator, vector_store):
        self.embedding_generator = embedding_generator
        self.vector_store = vector_store

    def retrieve(self, query: str, top_k: int = 3, where=None) -> list[dict]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        if hasattr(self.embedding_generator, "generate_query"):
            query_embedding = self.embedding_generator.generate_query(query)
        else:
            query_embedding = self.embedding_generator.generate([query])[0]

        return self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            where=where,
        )

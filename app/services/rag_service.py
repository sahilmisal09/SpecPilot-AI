class RAGService:
    def __init__(self, retriever, context_builder, llm_provider):
        self.retriever = retriever
        self.context_builder = context_builder
        self.llm_provider = llm_provider

    def answer(self, query: str, top_k: int = 5, where=None) -> dict:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string")
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        retrieved_docs = self.retriever.retrieve(
            query,
            top_k=top_k,
            where=where,
        )

        if not retrieved_docs:
            return {
                "answer": "I could not find relevant information in the available documentation.",
                "sources": []
            }

        rag_context = self.context_builder.build(query, retrieved_docs)
        if not rag_context["context"].strip():
            return {
                "answer": "I could not find relevant information in the available documentation.",
                "sources": []
            }

        prompt = (
            "You are SpecPilot AI, an API documentation assistant.\n"
            "Answer using only the supplied documentation context.\n"
            "If the answer is not supported by the context, clearly say so.\n"
            "Do not invent endpoints, parameters, or response schemas.\n\n"
            "Documentation Context:\n" + rag_context["context"] + "\n\n"
            "User Question: " + query + "\n\n"
            "Provide a clear and technically accurate answer."
        )

        answer = self.llm_provider.generate(prompt)
        return {
            "answer": answer,
            "sources": rag_context["sources"]
        }

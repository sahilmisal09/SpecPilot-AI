from app.services.application_factory import create_application_components


class FakeEmbeddingGenerator:
    def generate(self, texts):
        return [[float(len(text)), 1.0, 0.0] for text in texts]


class FakeVectorStore:
    def __init__(self):
        self.records = {}

    def add(self, ids, texts, embeddings, metadatas=None):
        for index, item_id in enumerate(ids):
            self.records[item_id] = {
                "content": texts[index],
                "embedding": embeddings[index],
                "metadata": metadatas[index] if metadatas else None,
            }

    def search(self, query_embedding, top_k=3):
        return []

    def count(self):
        return len(self.records)


class FakeLLM:
    def generate(self, prompt):
        return "documentation_search"


def test_factory_initializes_and_indexes_endpoints():
    embedding = FakeEmbeddingGenerator()
    store = FakeVectorStore()
    llm = FakeLLM()

    components = create_application_components(
        spec_path="data/sample_openapi.yaml",
        llm_provider=llm,
        embedding_generator=embedding,
        vector_store=store,
    )

    assert len(components.endpoints) == 3
    assert len(store.records) == 3
    assert components.retriever.embedding_generator is embedding
    assert components.retriever.vector_store is store
    assert components.rag_service.retriever is components.retriever
    assert components.agent is not None
    assert all(item_id.startswith("openapi_") for item_id in store.records)

    print("Application Factory integration test passed!")
    print("Extracted endpoints:", len(components.endpoints))
    print("Indexed documents:", len(store.records))
    print("Shared dependencies: verified")

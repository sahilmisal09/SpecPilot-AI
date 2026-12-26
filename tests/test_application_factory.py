import pytest

from app.services import application_factory
from app.services.application_factory import create_application_components


class FakeEmbeddingGenerator:
    dimensions = 384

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


def test_factory_selects_gemini_embedding_backend(monkeypatch):
    created = {}

    class FakeGeminiEmbeddingGenerator(FakeEmbeddingGenerator):
        def __init__(self, dimensions):
            self.dimensions = dimensions
            created["dimensions"] = dimensions

    class FakePostgresVectorStore(FakeVectorStore):
        def __init__(self, dimensions):
            super().__init__()
            created["vector_dimensions"] = dimensions

    monkeypatch.setattr(
        application_factory.settings, "EMBEDDING_BACKEND", "gemini"
    )
    monkeypatch.setattr(
        application_factory.settings, "EMBEDDING_DIMENSIONS", 768
    )
    monkeypatch.setattr(
        application_factory.settings, "VECTOR_STORE_BACKEND", "postgres"
    )
    monkeypatch.setattr(
        application_factory, "GeminiEmbeddingGenerator",
        FakeGeminiEmbeddingGenerator,
    )
    monkeypatch.setattr(
        application_factory, "PostgresVectorStore",
        FakePostgresVectorStore,
    )

    components = create_application_components(
        spec_path="data/sample_openapi.yaml",
        llm_provider=FakeLLM(),
    )

    assert isinstance(
        components.embedding_generator,
        FakeGeminiEmbeddingGenerator,
    )
    assert components.embedding_generator.dimensions == 768
    assert created["dimensions"] == 768
    assert created["vector_dimensions"] == 768


def test_factory_passes_dimensions_to_postgres(monkeypatch):
    created = {}

    class FakeGeminiEmbeddingGenerator(FakeEmbeddingGenerator):
        def __init__(self, dimensions):
            self.dimensions = dimensions

    class FakePostgresVectorStore(FakeVectorStore):
        def __init__(self, dimensions):
            super().__init__()
            created["dimensions"] = dimensions

    monkeypatch.setattr(
        application_factory.settings, "EMBEDDING_BACKEND", "gemini"
    )
    monkeypatch.setattr(
        application_factory.settings, "EMBEDDING_DIMENSIONS", 768
    )
    monkeypatch.setattr(
        application_factory.settings, "VECTOR_STORE_BACKEND", "postgres"
    )
    monkeypatch.setattr(
        application_factory, "GeminiEmbeddingGenerator",
        FakeGeminiEmbeddingGenerator,
    )
    monkeypatch.setattr(
        application_factory, "PostgresVectorStore",
        FakePostgresVectorStore,
    )

    components = create_application_components(
        spec_path="data/sample_openapi.yaml",
        llm_provider=FakeLLM(),
    )

    assert created["dimensions"] == 768
    assert isinstance(components.vector_store, FakePostgresVectorStore)


def test_factory_rejects_incompatible_chroma_dimensions(monkeypatch):
    class FakeGeminiEmbeddingGenerator(FakeEmbeddingGenerator):
        def __init__(self, dimensions):
            self.dimensions = dimensions

    monkeypatch.setattr(
        application_factory.settings, "EMBEDDING_BACKEND", "gemini"
    )
    monkeypatch.setattr(
        application_factory.settings, "EMBEDDING_DIMENSIONS", 768
    )
    monkeypatch.setattr(
        application_factory.settings, "VECTOR_STORE_BACKEND", "chroma"
    )
    monkeypatch.setattr(
        application_factory, "GeminiEmbeddingGenerator",
        FakeGeminiEmbeddingGenerator,
    )

    with pytest.raises(
        ValueError,
        match="ChromaDB requires 384-dimensional embeddings",
    ):
        create_application_components(
            spec_path="data/sample_openapi.yaml",
            llm_provider=FakeLLM(),
        )
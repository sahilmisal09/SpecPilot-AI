
from types import SimpleNamespace

import pytest

from app.embeddings.gemini_embedding_generator import (
    GeminiEmbeddingGenerator,
)


class FakeModels:
    def __init__(self):
        self.calls = []
        self.response = None

    def embed_content(self, **kwargs):
        self.calls.append(kwargs)
        return self.response


class FakeClient:
    def __init__(self):
        self.models = FakeModels()


@pytest.fixture
def generator():
    client = FakeClient()
    client.models.response = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=[0.1, 0.2, 0.3]),
            SimpleNamespace(values=[0.4, 0.5, 0.6]),
        ]
    )

    return GeminiEmbeddingGenerator(
        dimensions=3,
        client=client,
    )


def test_generate_document_embeddings(generator):
    result = generator.generate(["Document one", "Document two"])

    assert len(result) == 2
    assert result[0] == [0.1, 0.2, 0.3]
    assert result[1] == [0.4, 0.5, 0.6]

    call = generator.client.models.calls[0]
    assert call["config"].task_type == "RETRIEVAL_DOCUMENT"
    assert call["config"].output_dimensionality == 3


def test_generate_query_embedding(generator):
    generator.client.models.response = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=[0.1, 0.2, 0.3])
        ]
    )

    result = generator.generate_query("Find an API endpoint")

    assert result == [0.1, 0.2, 0.3]

    call = generator.client.models.calls[0]
    assert call["config"].task_type == "RETRIEVAL_QUERY"


def test_generate_empty_list_returns_empty(generator):
    assert generator.generate([]) == []
    assert generator.client.models.calls == []


def test_generate_rejects_non_list(generator):
    with pytest.raises(TypeError):
        generator.generate("invalid")


def test_generate_rejects_empty_text(generator):
    with pytest.raises(ValueError):
        generator.generate(["valid", "  "])


def test_generate_query_rejects_empty_query(generator):
    with pytest.raises(ValueError):
        generator.generate_query("")


def test_rejects_invalid_dimensions():
    with pytest.raises(ValueError):
        GeminiEmbeddingGenerator(dimensions=0, client=FakeClient())


def test_rejects_unexpected_embedding_count(generator):
    generator.client.models.response = SimpleNamespace(embeddings=[])

    with pytest.raises(RuntimeError, match="embedding count"):
        generator.generate(["Document one"])


def test_rejects_wrong_embedding_dimensions(generator):
    generator.client.models.response = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=[0.1, 0.2])
        ]
    )

    with pytest.raises(RuntimeError, match="dimension"):
        generator.generate(["Document one"])

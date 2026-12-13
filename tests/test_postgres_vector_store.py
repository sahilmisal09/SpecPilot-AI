import pytest
from sqlalchemy import Column, MetaData, String, Table, Text
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import JSONB
from pgvector.sqlalchemy import Vector

from app.vectorstore.postgres_store import PostgresVectorStore


@pytest.fixture
def store():
    instance = PostgresVectorStore.__new__(PostgresVectorStore)
    metadata = MetaData()
    instance.table = Table(
        "test_vectors",
        metadata,
        Column("id", String(255), primary_key=True),
        Column("content", Text, nullable=False),
        Column("embedding", Vector(3), nullable=False),
        Column("metadata_json", JSONB, nullable=False),
    )
    return instance


def test_build_filter_for_single_equality(store):
    clause = store._build_filter({"user_id": {"$eq": "user-123"}})
    sql = str(clause.compile(dialect=postgresql.dialect()))
    assert "metadata_json" in sql
    assert "user_id" in str(clause.compile(dialect=postgresql.dialect()).params.values())


def test_build_filter_for_and(store):
    clause = store._build_filter({
        "$and": [
            {"user_id": {"$eq": "user-123"}},
            {"specification_id": {"$eq": "spec-456"}},
        ]
    })
    sql = str(clause.compile(dialect=postgresql.dialect()))
    assert " AND " in sql
    assert "user_id" in str(clause.compile(dialect=postgresql.dialect()).params.values())
    assert "specification_id" in str(clause.compile(dialect=postgresql.dialect()).params.values())


def test_build_filter_none_returns_none(store):
    assert store._build_filter(None) is None


@pytest.mark.parametrize("where", [
    "not-a-dict",
    {"$and": []},
    {"$and": [{"user_id": {"$eq": "x"}}, {"bad": {"$ne": "y"}}]},
    {"user_id": {"$ne": "user-123"}},
    {"$or": [{"user_id": {"$eq": "x"}}]},
    {"user_id": {"$eq": "x"}, "role": {"$eq": "admin"}},
])
def test_build_filter_rejects_unsupported_filters(store, where):
    with pytest.raises(ValueError):
        store._build_filter(where)


def test_add_rejects_mismatched_lengths(store):
    with pytest.raises(ValueError, match="matching lengths"):
        store.add(ids=["a"], texts=[], embeddings=[])


def test_add_rejects_wrong_embedding_dimension(store):
    with pytest.raises(ValueError, match="dimension"):
        store.add(ids=["a"], texts=["doc"], embeddings=[[1.0, 2.0]])


@pytest.mark.parametrize("top_k", [0, -1])
def test_search_rejects_non_positive_top_k(store, top_k):
    with pytest.raises(ValueError, match="top_k"):
        store.search([1.0, 0.0, 0.0], top_k=top_k)


def test_search_rejects_wrong_query_dimension(store):
    with pytest.raises(ValueError, match="dimension"):
        store.search([1.0, 0.0], top_k=3)


def test_delete_requires_ids_or_filter(store):
    with pytest.raises(ValueError, match="Provide IDs"):
        store.delete()

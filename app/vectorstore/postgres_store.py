from sqlalchemy import Column, MetaData, String, Table, Text, and_, delete, func, select, text
from sqlalchemy.dialects.postgresql import JSONB, insert
from pgvector.sqlalchemy import Vector

from app.database.connection import engine


class PostgresVectorStore:
    """PostgreSQL/pgvector implementation of the SpecPilot vector-store interface."""

    def __init__(self, dimensions=384, table_name="specpilot_vector_documents"):
        if engine is None:
            raise RuntimeError("DATABASE_URL must be configured for PostgreSQL vector storage.")
        if dimensions <= 0:
            raise ValueError("Embedding dimensions must be greater than zero.")

        self.engine = engine
        self.metadata = MetaData()
        self.table = Table(
            table_name,
            self.metadata,
            Column("id", String(255), primary_key=True),
            Column("content", Text, nullable=False),
            Column("embedding", Vector(dimensions), nullable=False),
            Column("metadata_json", JSONB, nullable=False, default=dict),
        )

        # This runs only when the PostgreSQL backend is explicitly selected.
        with self.engine.begin() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        self.metadata.create_all(self.engine)

    def _build_filter(self, where):
        if where is None:
            return None
        if not isinstance(where, dict):
            raise ValueError("Metadata filter must be a dictionary.")
        if "$and" in where:
            if len(where) != 1 or not isinstance(where["$and"], list) or not where["$and"]:
                raise ValueError("Invalid $and metadata filter.")
            return and_(*[self._build_filter(item) for item in where["$and"]])
        if len(where) != 1:
            raise ValueError("Each metadata filter must contain one field.")
        key, condition = next(iter(where.items()))
        if key.startswith("$") or not isinstance(condition, dict) or set(condition) != {"$eq"}:
            raise ValueError("Only the $eq metadata operator is supported.")
        return self.table.c.metadata_json[key].astext == str(condition["$eq"])

    def add(self, ids, texts, embeddings, metadatas=None):
        if not (len(ids) == len(texts) == len(embeddings)):
            raise ValueError("IDs, texts and embeddings must have matching lengths.")
        if metadatas is not None and len(metadatas) != len(ids):
            raise ValueError("Metadatas must have the same length as IDs.")
        if not ids:
            return
        rows = []
        for i, (doc_id, content, embedding) in enumerate(zip(ids, texts, embeddings)):
            vector = [float(v) for v in embedding]
            if len(vector) != self.table.c.embedding.type.dim:
                raise ValueError("Embedding dimension does not match the vector column.")
            rows.append({"id": str(doc_id), "content": content, "embedding": vector, "metadata_json": (metadatas[i] or {}) if metadatas is not None else {}})
        statement = insert(self.table).values(rows)
        statement = statement.on_conflict_do_update(
            index_elements=[self.table.c.id],
            set_={"content": statement.excluded.content, "embedding": statement.excluded.embedding, "metadata_json": statement.excluded.metadata_json},
        )
        with self.engine.begin() as connection:
            connection.execute(statement)

    def search(self, query_embedding, top_k=3, where=None):
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")
        vector = [float(v) for v in query_embedding]
        if len(vector) != self.table.c.embedding.type.dim:
            raise ValueError("Query embedding dimension does not match vector column.")
        distance = self.table.c.embedding.cosine_distance(vector).label("distance")
        statement = select(self.table.c.id, self.table.c.content, self.table.c.metadata_json, distance).order_by(distance).limit(top_k)
        filter = self._build_filter(where)
        if filter is not None:
            statement = statement.where(filter)
        with self.engine.connect() as connection:
            rows = connection.execute(statement).mappings().all()
        return [{"id": r["id"], "content": r["content"], "metadata": r["metadata_json"], "distance": float(r["distance"])} for r in rows]

    def count(self):
        statement = select(func.count()).select_from(self.table)
        with self.engine.connect() as connection:
            return connection.execute(statement).scalar_one()

    def delete(self, ids=None, where=None):
        if ids is None and where is None:
            raise ValueError("Provide IDs or a metadata filter for deletion.")
        statement = delete(self.table)
        if ids is not None:
            if not ids:
                return
            statement = statement.where(self.table.c.id.in_([str(x) for x in ids]))
        filter = self._build_filter(where)
        if filter is not None:
            statement = statement.where(filter)
        with self.engine.begin() as connection:
            connection.execute(statement)

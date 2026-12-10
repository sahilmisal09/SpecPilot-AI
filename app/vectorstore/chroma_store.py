import chromadb
from pathlib import Path


class ChromaVectorStore:
    def __init__(self, persist_dir="data/chroma_db", collection_name="specpilot_docs"):
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def add(self, ids, texts, embeddings, metadatas=None):
        if not (len(ids) == len(texts) == len(embeddings)):
            raise ValueError("IDs, texts and embeddings must have matching lengths")
        if metadatas is not None and len(metadatas) != len(ids):
            raise ValueError("Metadatas must have the same length as IDs")
        if not ids:
            return

        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def search(self, query_embedding, top_k=3, where=None):
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        total = self.count()
        if total == 0:
            return []

        query_args = {
            "query_embeddings": [query_embedding],
            "n_results": min(top_k, total),
        }

        if where is not None:
            query_args["where"] = where

        result = self.collection.query(**query_args)
        matches = []

        for i, doc in enumerate(result["documents"][0]):
            metadata_rows = result["metadatas"][0]
            matches.append({
                "id": result["ids"][0][i],
                "content": doc,
                "metadata": metadata_rows[i] if metadata_rows else None,
                "distance": result["distances"][0][i],
            })

        return matches

    def count(self):
        return self.collection.count()

    def delete(self, ids=None, where=None):
        if ids is None and where is None:
            raise ValueError("Provide IDs or a metadata filter for deletion")

        delete_args = {}
        if ids is not None:
            delete_args["ids"] = ids
        if where is not None:
            delete_args["where"] = where

        self.collection.delete(**delete_args)

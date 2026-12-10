from app.vectorstore.chroma_store import ChromaVectorStore

store = ChromaVectorStore(persist_dir="data/test_chroma_db", collection_name="test_docs")
store.add(ids=["doc1", "doc2", "doc3"], texts=["GET /users returns users", "POST /users creates a user", "Bearer token authentication"], embeddings=[[0.1]*384, [0.2]*384, [0.3]*384], metadatas=[{"source":"test"}, {"source":"test"}, {"source":"test"}])
assert store.count() == 3
results = store.search([0.1]*384, top_k=2)
assert len(results) == 2
assert results[0]["id"] == "doc1"
assert results[0]["content"] == "GET /users returns users"
assert results[0]["metadata"]["source"] == "test"
assert len(store.search([0.1]*384, top_k=5)) == 3
print("ChromaDB Vector Store tests passed!")
print("Stored documents:", store.count())
print("Search results:", len(results))
print("Top match:", results[0]["content"])

from app.embeddings.embedding_generator import EmbeddingGenerator
from app.vectorstore.chroma_store import ChromaVectorStore
from app.retrieval.retriever import Retriever

embedder = EmbeddingGenerator()
store = ChromaVectorStore(persist_dir="data/test_retrieval_db", collection_name="retrieval_test")

documents = ["GET /users returns a list of users", "POST /users creates a new user", "Authentication requires a Bearer token"]
embeddings = embedder.generate(documents)
store.add(ids=["user_get", "user_post", "auth_info"], texts=documents, embeddings=embeddings, metadatas=[{"source":"api_docs"}, {"source":"api_docs"}, {"source":"security_docs"}])

retriever = Retriever(embedder, store)
results = retriever.retrieve("How can I get all users?", top_k=2)

assert len(results) == 2
assert results[0]["content"]
print("Retrieval integration test passed!")
print("Retrieved documents:", len(results))
for item in results:
    print("-", item["content"])

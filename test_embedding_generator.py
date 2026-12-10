from app.embeddings.embedding_generator import EmbeddingGenerator

generator = EmbeddingGenerator()
texts = [
    "GET /users returns a list of users",
    "POST /users creates a new user",
    "API authentication uses a bearer token",
]
embeddings = generator.generate(texts)

assert len(embeddings) == len(texts)
assert len(embeddings[0]) == 384
assert all(abs(sum(value * value for value in vector) - 1.0) < 0.01 for vector in embeddings)
assert generator.generate([]) == []

try:
    generator.generate(["valid text", "   "])
    raise AssertionError("Empty text should raise ValueError")
except ValueError:
    pass

print("Embedding Generator tests passed!")
print("Total embeddings:", len(embeddings))
print("Embedding dimensions:", len(embeddings[0]))

from app.ingestion.chunker import DocumentChunker

text = "one two three four five six seven eight nine ten eleven twelve"
chunks = DocumentChunker.chunk(
    text,
    metadata={"source": "sample.md", "type": "markdown"},
    chunk_size=5,
    overlap=2,
)

assert len(chunks) == 4
assert chunks[0]["content"] == "one two three four five"
assert chunks[1]["content"] == "four five six seven eight"
assert chunks[0]["metadata"]["source"] == "sample.md"
assert chunks[0]["metadata"]["chunk_index"] == 0
assert chunks[1]["metadata"]["chunk_index"] == 1
assert all(chunk["content"].strip() for chunk in chunks)
assert DocumentChunker.chunk("   ") == []

try:
    DocumentChunker.chunk("hello", chunk_size=5, overlap=5)
    raise AssertionError("Invalid overlap should raise ValueError")
except ValueError:
    pass

print("Document Chunker tests passed!")
print("Total chunks:", len(chunks))
for chunk in chunks:
    print(chunk["metadata"]["chunk_index"], ":", chunk["content"])

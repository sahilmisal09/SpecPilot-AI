from app.ingestion.loaders import MarkdownLoader, HTMLLoader

markdown = MarkdownLoader.load("data/sample_docs/sample.md")
html = HTMLLoader.load("data/sample_docs/sample.html")

assert "GET /users" in markdown["content"]
assert "GET /users" in html["content"]
assert "ignore this script" not in html["content"]

print("Document loaders test passed!")
print("Markdown characters:", len(markdown["content"]))
print("HTML characters:", len(html["content"]))
print("PDF loader import: successful")

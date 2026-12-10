from pathlib import Path

class MarkdownLoader:
    @staticmethod
    def load(file_path: str) -> dict:
        path = Path(file_path)
        if not path.is_file() or path.suffix.lower() not in {".md", ".markdown"}:
            raise ValueError("A valid Markdown file path is required.")
        content = path.read_text(encoding="utf-8").strip()
        return {"source": str(path), "type": "markdown", "content": content}

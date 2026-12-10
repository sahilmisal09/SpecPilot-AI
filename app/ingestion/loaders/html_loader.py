from pathlib import Path
from html.parser import HTMLParser

class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip_depth += 1
        elif tag in {"p", "div", "br", "h1", "h2", "h3", "li"} and not self.skip_depth:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.skip_depth:
            self.skip_depth -= 1
        elif tag in {"p", "div", "li"} and not self.skip_depth:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip_depth and data.strip():
            self.parts.append(data.strip())

class HTMLLoader:
    @staticmethod
    def load(file_path: str) -> dict:
        path = Path(file_path)
        if not path.is_file() or path.suffix.lower() not in {".html", ".htm"}:
            raise ValueError("A valid HTML file path is required.")
        parser = _TextExtractor()
        parser.feed(path.read_text(encoding="utf-8"))
        content = "\n".join(part for part in parser.parts if part.strip())
        return {"source": str(path), "type": "html", "content": content}

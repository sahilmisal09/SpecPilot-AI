from pathlib import Path
from pypdf import PdfReader

class PDFLoader:
    @staticmethod
    def load(file_path: str) -> dict:
        path = Path(file_path)
        if not path.is_file() or path.suffix.lower() != ".pdf":
            raise ValueError("A valid PDF file path is required.")
        reader = PdfReader(str(path))
        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append({"page": page_number, "content": text.strip()})
        return {"source": str(path), "type": "pdf", "pages": pages, "content": "\n\n".join(p["content"] for p in pages)}

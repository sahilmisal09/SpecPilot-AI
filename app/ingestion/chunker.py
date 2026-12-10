from typing import Any


class DocumentChunker:
    @staticmethod
    def chunk(
        text: str,
        metadata: dict[str, Any] | None = None,
        chunk_size: int = 500,
        overlap: int = 80,
    ) -> list[dict[str, Any]]:
        if not isinstance(text, str):
            raise TypeError("Input text must be a string")
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero")
        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be non-negative and smaller than chunk_size")

        words = text.split()
        if not words:
            return []

        base_metadata = dict(metadata or {})
        chunks = []
        step = chunk_size - overlap

        for start in range(0, len(words), step):
            chunk_words = words[start : start + chunk_size]
            if not chunk_words:
                break
            chunk_metadata = {
                **base_metadata,
                "chunk_index": len(chunks),
            }
            chunks.append({
                "content": " ".join(chunk_words),
                "metadata": chunk_metadata,
            })
            if start + chunk_size >= len(words):
                break

        return chunks

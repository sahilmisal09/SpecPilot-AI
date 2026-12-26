
from google import genai
from google.genai import types

from app.core.config import settings


class GeminiEmbeddingGenerator:
    def __init__(
        self,
        model_name: str = "gemini-embedding-001",
        dimensions: int = 768,
        api_key: str | None = None,
        client=None,
    ):
        if dimensions <= 0:
            raise ValueError("Embedding dimensions must be positive.")

        self.model_name = model_name
        self.dimensions = dimensions

        if client is not None:
            self.client = client
        else:
            configured_key = api_key

            if configured_key is None and settings.GEMINI_API_KEY:
                configured_key = (
                    settings.GEMINI_API_KEY.get_secret_value()
                )

            if not configured_key:
                raise ValueError("GEMINI_API_KEY is missing.")

            self.client = genai.Client(api_key=configured_key)

    def _embed(self, texts: list[str], task_type: str):
        if not isinstance(texts, list):
            raise TypeError("texts must be a list of strings.")

        if not all(isinstance(item, str) for item in texts):
            raise TypeError("Every text must be a string.")

        if any(not item.strip() for item in texts):
            raise ValueError("Texts must not be empty.")

        if not texts:
            return []

        response = self.client.models.embed_content(
            model=self.model_name,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=self.dimensions,
            ),
        )

        embeddings = response.embeddings or []

        if len(embeddings) != len(texts):
            raise RuntimeError("Gemini returned an unexpected embedding count.")

        vectors = [item.values for item in embeddings]

        if any(len(vector) != self.dimensions for vector in vectors):
            raise RuntimeError("Gemini returned an unexpected vector dimension.")

        return vectors

    def generate(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts, "RETRIEVAL_DOCUMENT")

    def generate_query(self, query: str) -> list[float]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        return self._embed([query], "RETRIEVAL_QUERY")[0]

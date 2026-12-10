from google import genai
from app.core.config import settings

class GeminiProvider:
    def __init__(self, model="gemini-3.5-flash-lite", api_key=None, client=None):
        self.model = model
        if client is not None:
            self.client = client
            return
        configured_key = api_key
        if configured_key is None and settings.GEMINI_API_KEY is not None:
            configured_key = settings.GEMINI_API_KEY.get_secret_value()
        if not configured_key:
            raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")
        self.client = genai.Client(api_key=configured_key)

    def generate(self, prompt: str) -> str:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string")
        response = self.client.models.generate_content(model=self.model, contents=prompt)
        if not response.text:
            raise RuntimeError("Gemini returned an empty response")
        return response.text

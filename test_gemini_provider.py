from types import SimpleNamespace
from app.llm.gemini_provider import GeminiProvider

class FakeModels:
    def generate_content(self, model, contents):
        assert model == "gemini-3.5-flash-lite"
        assert contents == "Explain REST API"
        return SimpleNamespace(text="A REST API allows applications to communicate over HTTP.")

class FakeClient:
    def __init__(self):
        self.models = FakeModels()

provider = GeminiProvider(client=FakeClient())
result = provider.generate("Explain REST API")
assert "REST API" in result
print("Gemini Provider mock tests passed!")
print("Generated response:", result)

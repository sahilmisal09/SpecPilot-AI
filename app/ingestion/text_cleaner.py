import re
import unicodedata

class TextCleaner:
    @staticmethod
    def clean(text: str) -> str:
        if not isinstance(text, str):
            raise TypeError("Input must be a string")
        text = unicodedata.normalize("NFKC", text)
        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
        text = "\n".join(line.strip() for line in text.splitlines())
        return text.strip()

    @staticmethod
    def normalize(text: str) -> str:
        return TextCleaner.clean(text).lower()

    @staticmethod
    def remove_empty(documents: list) -> list:
        return [doc for doc in documents if isinstance(doc.get("content"), str) and doc["content"].strip()]

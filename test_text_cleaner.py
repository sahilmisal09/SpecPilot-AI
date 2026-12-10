from app.ingestion.text_cleaner import TextCleaner

sample = "  Hello    World!  \n\n\n This is SpecPilot AI.  "
cleaned = TextCleaner.clean(sample)
normalized = TextCleaner.normalize(sample)

assert cleaned == "Hello World!\n\nThis is SpecPilot AI."
assert normalized == cleaned.lower()
assert len(TextCleaner.remove_empty([{"content": "Hello"}, {"content": "  "}, {"content": "World"}])) == 2

print("Text Cleaner tests passed!")
print("Cleaned:", repr(cleaned))
print("Normalized:", normalized)

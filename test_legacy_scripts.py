import subprocess
import sys
import pytest

SCRIPTS = [
    "test_chroma_store.py",
    "test_chunker.py",
    "test_config.py",
    "test_document_loaders.py",
    "test_embedding_generator.py",
    "test_endpoint_extractor.py",
    "test_gemini_provider.py",
    "test_parser.py",
    "test_rag_context.py",
    "test_rag_service.py",
    "test_retrieval.py",
    "test_text_cleaner.py",
]

@pytest.mark.parametrize("script", SCRIPTS)
def test_existing_script(script):
    result = subprocess.run(
        [sys.executable, script],
        capture_output=True,
        text=True,
        timeout=240
    )
    assert result.returncode == 0, (
        f"{script} failed.\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    )

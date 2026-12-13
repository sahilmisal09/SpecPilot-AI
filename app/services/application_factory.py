import hashlib
import json
from dataclasses import dataclass

from app.agents.orchestrator import create_agent_orchestrator
from app.core.config import settings
from app.embeddings.embedding_generator import EmbeddingGenerator
from app.ingestion.endpoint_extractor import EndpointExtractor
from app.ingestion.openapi_parser import OpenAPIParser
from app.llm.gemini_provider import GeminiProvider
from app.rag.context_builder import RAGContextBuilder
from app.retrieval.retriever import Retriever
from app.services.rag_service import RAGService
from app.vectorstore.chroma_store import ChromaVectorStore
from app.vectorstore.postgres_store import PostgresVectorStore


@dataclass
class ApplicationComponents:
    llm_provider: object
    embedding_generator: object
    vector_store: object
    retriever: object
    rag_service: object
    agent: object
    endpoints: list


def create_application_components(
    spec_path="data/sample_openapi.yaml",
    persist_dir="data/chroma_db",
    collection_name="specpilot_docs",
    llm_provider=None,
    embedding_generator=None,
    vector_store=None,
):
    """Initialize and connect all core SpecPilot AI components."""
    if llm_provider is None:
        llm_provider = GeminiProvider()

    specification = OpenAPIParser.parse(spec_path)
    endpoints = EndpointExtractor.extract(specification)

    if not endpoints:
        raise ValueError("The OpenAPI specification contains no supported endpoints.")

    if embedding_generator is None:
        embedding_generator = EmbeddingGenerator()

    if vector_store is None:
        backend = settings.VECTOR_STORE_BACKEND.strip().lower()
        if backend == "chroma":
            vector_store = ChromaVectorStore(
                persist_dir=persist_dir,
                collection_name=collection_name,
            )
        elif backend == "postgres":
            vector_store = PostgresVectorStore(dimensions=384)
        else:
            raise ValueError("Unsupported VECTOR_STORE_BACKEND: " + backend)

    documents = []
    ids = []
    metadatas = []

    for endpoint in endpoints:
        method = endpoint["method"]
        path = endpoint["path"]
        document = (
            "API Endpoint Documentation\n"
            "HTTP Method: " + method + "\n"
            "Path: " + path + "\n"
            "Details:\n" + json.dumps(endpoint, indent=2, default=str)
        )
        endpoint_hash = hashlib.sha256(
            (method + ":" + path).encode("utf-8")
        ).hexdigest()[:16]
        ids.append("openapi_" + endpoint_hash)
        documents.append(document)
        metadatas.append({
            "source": str(spec_path),
            "type": "openapi_endpoint",
            "method": method,
            "path": path,
            "summary": str(endpoint.get("summary", "")),
        })

    embeddings = embedding_generator.generate(documents)
    vector_store.add(
        ids=ids,
        texts=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    retriever = Retriever(embedding_generator, vector_store)
    context_builder = RAGContextBuilder()
    rag_service = RAGService(retriever, context_builder, llm_provider)
    agent = create_agent_orchestrator(retriever, llm_provider, endpoints)

    return ApplicationComponents(
        llm_provider=llm_provider,
        embedding_generator=embedding_generator,
        vector_store=vector_store,
        retriever=retriever,
        rag_service=rag_service,
        agent=agent,
        endpoints=endpoints,
    )

import uuid
from contextlib import asynccontextmanager

from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import SessionLocal
from app.database.models import User


class FakeRAGService:
    def answer(self, query, top_k=5, where=None):
        return {
            "answer": "Fake documentation answer",
            "sources": [],
            "query": query,
        }


class FakeAgent:
    def invoke(self, state):
        return {
            "answer": "Fake agent response",
            "selected_tool": "documentation_search",
        }


class FakeComponents:
    endpoints = [
        {"method": "GET", "path": "/users", "summary": "Get users"},
        {"method": "POST", "path": "/users", "summary": "Create user"},
    ]
    rag_service = FakeRAGService()
    agent = FakeAgent()


@asynccontextmanager
async def isolated_lifespan(application):
    yield


app.router.lifespan_context = isolated_lifespan


def test_api_routes():
    app.state.components = FakeComponents()

    email = f"api-test-{uuid.uuid4().hex}@example.com"
    password = "TestPassword123"
    db = SessionLocal()

    try:
        with TestClient(app) as client:
            assert client.get("/").status_code == 200
            assert client.get("/health").json()["components_initialized"] is True

            endpoints = client.get("/api/endpoints")
            assert endpoints.status_code == 200
            assert endpoints.json()["count"] == 2

            register = client.post(
                "/api/auth/register",
                json={"email": email, "password": password},
            )
            assert register.status_code in (200, 201), register.text

            login = client.post(
                "/api/auth/login",
                json={"email": email, "password": password},
            )
            assert login.status_code == 200, login.text

            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            answer = client.post(
                "/api/ask",
                json={"query": "How to get users?"},
                headers=headers,
            )
            assert answer.status_code == 200, answer.text
            assert answer.json()["answer"] == "Fake documentation answer"

            agent = client.post(
                "/api/agent",
                json={"query": "Find user endpoint"},
                headers=headers,
            )
            assert agent.status_code == 200, agent.text
            assert agent.json()["selected_tool"] == "documentation_search"

            invalid = client.post(
                "/api/ask",
                json={"query": ""},
                headers=headers,
            )
            assert invalid.status_code == 422

        print("FastAPI API tests passed!")
        print("Root, health, endpoints, authentication, RAG, agent and validation: verified")

    finally:
        db.expire_all()
        test_user = db.query(User).filter(User.email == email).first()
        if test_user:
            db.delete(test_user)
            db.commit()
        db.close()
        app.state.components = None

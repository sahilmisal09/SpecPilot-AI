from contextlib import asynccontextmanager
from types import SimpleNamespace
import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import SessionLocal
from app.database.models import User, Conversation, Message


class FakeRAGService:
    def answer(self, query, top_k=5, where=None):
        return {
            "answer": "Documentation answer for: " + query,
            "sources": [],
        }


class FakeAgent:
    def invoke(self, state):
        return {
            "answer": "Agent answer for: " + state["query"],
            "selected_tool": "documentation_search",
        }


def test_ai_responses_are_saved_in_database(monkeypatch):
    email = f"persistence-{uuid.uuid4().hex}@example.com"

    fake_components = SimpleNamespace(
        rag_service=FakeRAGService(),
        agent=FakeAgent(),
    )

    @asynccontextmanager
    async def fake_lifespan(application):
        application.state.components = fake_components
        yield
        application.state.components = None

    monkeypatch.setattr(app.router, "lifespan_context", fake_lifespan)

    db = SessionLocal()
    user_id = None

    try:
        with TestClient(app) as client:
            registration = client.post(
                "/api/auth/register",
                json={
                    "email": email,
                    "password": "TestPassword123!",
                },
            )
            assert registration.status_code == 201

            user = db.query(User).filter_by(email=email).first()
            user_id = user.id

            login = client.post(
                "/api/auth/login",
                json={
                    "email": email,
                    "password": "TestPassword123!",
                },
            )
            assert login.status_code == 200

            headers = {
                "Authorization": f"Bearer {login.json()['access_token']}"
            }

            ask = client.post(
                "/api/ask",
                json={"query": "Explain GET users endpoint"},
                headers=headers,
            )
            assert ask.status_code == 200
            conversation_id = ask.json()["conversation_id"]

            agent = client.post(
                "/api/agent",
                json={
                    "query": "Find users endpoint",
                    "conversation_id": conversation_id,
                },
                headers=headers,
            )
            assert agent.status_code == 200
            assert agent.json()["conversation_id"] == conversation_id

            db.expire_all()
            conversation = db.get(Conversation, conversation_id)
            messages = (
                db.query(Message)
                .filter_by(conversation_id=conversation_id)
                .order_by(Message.id)
                .all()
            )

            assert conversation.user_id == user_id
            assert len(messages) == 4
            assert messages[0].role == "user"
            assert messages[1].role == "assistant"
            assert messages[2].role == "user"
            assert messages[3].role == "assistant"

            print("AI conversation persistence: SUCCESS")

    finally:
        if user_id is not None:
            db.expire_all()
            user = db.get(User, user_id)
            if user:
                db.delete(user)
                db.commit()
        db.close()

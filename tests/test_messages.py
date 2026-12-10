import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import SessionLocal
from app.database.models import User


def cleanup_user(email):
    db = SessionLocal()
    try:
        user = db.query(User).filter_by(email=email).first()
        if user:
            db.delete(user)
            db.commit()
    finally:
        db.close()


def create_test_user(client):
    email = f"message-{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"

    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": password},
    )
    assert response.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200

    return email, {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }


def test_create_and_retrieve_message():
    with TestClient(app) as client:
        email, headers = create_test_user(client)

        try:
            conversation = client.post(
                "/api/conversations",
                json={"title": "Message API Test"},
                headers=headers,
            )
            assert conversation.status_code == 201
            conversation_id = conversation.json()["id"]

            created = client.post(
                f"/api/conversations/{conversation_id}/messages",
                json={"content": "Hello SpecPilot"},
                headers=headers,
            )
            assert created.status_code == 201
            assert created.json()["content"] == "Hello SpecPilot"
            assert created.json()["role"] == "user"

            retrieved = client.get(
                f"/api/conversations/{conversation_id}/messages",
                headers=headers,
            )
            assert retrieved.status_code == 200
            assert len(retrieved.json()) == 1
            assert retrieved.json()[0]["content"] == "Hello SpecPilot"

        finally:
            cleanup_user(email)


def test_other_user_cannot_create_message():
    with TestClient(app) as client:
        email_a, headers_a = create_test_user(client)
        email_b, headers_b = create_test_user(client)

        try:
            conversation = client.post(
                "/api/conversations",
                json={"title": "Private Conversation"},
                headers=headers_a,
            )
            conversation_id = conversation.json()["id"]

            response = client.post(
                f"/api/conversations/{conversation_id}/messages",
                json={"content": "Unauthorized message"},
                headers=headers_b,
            )
            assert response.status_code == 404

        finally:
            cleanup_user(email_a)
            cleanup_user(email_b)


def test_message_rejects_empty_content():
    with TestClient(app) as client:
        email, headers = create_test_user(client)

        try:
            conversation = client.post(
                "/api/conversations",
                json={"title": "Validation Test"},
                headers=headers,
            )
            conversation_id = conversation.json()["id"]

            response = client.post(
                f"/api/conversations/{conversation_id}/messages",
                json={"content": ""},
                headers=headers,
            )
            assert response.status_code == 422

        finally:
            cleanup_user(email)

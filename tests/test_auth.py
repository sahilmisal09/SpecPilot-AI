import uuid
from contextlib import asynccontextmanager
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.security import create_access_token
from app.database.connection import SessionLocal
from app.database.models import User


@asynccontextmanager
async def isolated_lifespan(application):
    yield


app.router.lifespan_context = isolated_lifespan


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def registered_user(client):
    email = f"auth-test-{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"

    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": password},
    )
    assert response.status_code == 201

    db = SessionLocal()
    user = db.query(User).filter_by(email=email).first()
    user_id = user.id
    db.close()

    yield {"email": email, "password": password, "user_id": user_id}

    db = SessionLocal()
    try:
        user = db.get(User, user_id)
        if user:
            db.delete(user)
            db.commit()
    finally:
        db.close()


def test_duplicate_email_registration(client, registered_user):
    response = client.post(
        "/api/auth/register",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert response.status_code == 409


def test_login_rejects_wrong_password(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={
            "email": registered_user["email"],
            "password": "WrongPassword123!",
        },
    )
    assert response.status_code == 401


def test_invalid_jwt_rejected(client):
    response = client.get(
        "/api/conversations",
        headers={"Authorization": "Bearer invalid.token.value"},
    )
    assert response.status_code == 401


def test_expired_jwt_rejected(client, registered_user):
    token = create_access_token(
        {"sub": str(registered_user["user_id"])},
        expires_delta=timedelta(seconds=-1),
    )

    response = client.get(
        "/api/conversations",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401

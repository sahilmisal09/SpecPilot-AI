from contextlib import asynccontextmanager
import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import SessionLocal
from app.database.models import ApiSpecification, User


OPENAPI_YAML = """
openapi: 3.0.3
info:
  title: Test API
  version: 1.0.0
paths:
  /items:
    get:
      summary: Get all items
      responses:
        "200":
          description: Successful response
"""


class FakeEmbeddingGenerator:
    def generate(self, documents):
        return [[0.1] * 384 for _ in documents]


class FakeVectorStore:
    def __init__(self):
        self.documents = {}

    def add(self, ids, texts, embeddings, metadatas):
        for item_id, text in zip(ids, texts):
            self.documents[item_id] = text

    def delete(self, ids=None, where=None):
        for item_id in ids or []:
            self.documents.pop(item_id, None)


class FakeComponents:
    def __init__(self):
        self.embedding_generator = FakeEmbeddingGenerator()
        self.vector_store = FakeVectorStore()


@asynccontextmanager
async def isolated_lifespan(application):
    yield


app.router.lifespan_context = isolated_lifespan


def test_specification_upload_and_duplicate_detection():
    db = SessionLocal()
    first_email = f"spec-test-{uuid.uuid4().hex}@example.com"
    second_email = f"spec-test-{uuid.uuid4().hex}@example.com"
    password = "TestPassword123"

    app.state.components = FakeComponents()

    try:
        with TestClient(app) as client:
            first_register = client.post(
                "/api/auth/register",
                json={"email": first_email, "password": password},
            )
            assert first_register.status_code in (200, 201), first_register.text

            second_register = client.post(
                "/api/auth/register",
                json={"email": second_email, "password": password},
            )
            assert second_register.status_code in (200, 201), second_register.text

            first_login = client.post(
                "/api/auth/login",
                json={"email": first_email, "password": password},
            )
            second_login = client.post(
                "/api/auth/login",
                json={"email": second_email, "password": password},
            )

            assert first_login.status_code == 200, first_login.text
            assert second_login.status_code == 200, second_login.text

            first_headers = {
                "Authorization": f"Bearer {first_login.json()['access_token']}"
            }
            second_headers = {
                "Authorization": f"Bearer {second_login.json()['access_token']}"
            }

            upload = client.post(
                "/api/specifications/upload",
                headers=first_headers,
                files={"file": ("test.yaml", OPENAPI_YAML, "application/yaml")},
            )
            assert upload.status_code == 201, upload.text
            assert upload.json()["endpoint_count"] == 1

            duplicate = client.post(
                "/api/specifications/upload",
                headers=first_headers,
                files={"file": ("test.yaml", OPENAPI_YAML, "application/yaml")},
            )
            assert duplicate.status_code == 409, duplicate.text

            other_user_upload = client.post(
                "/api/specifications/upload",
                headers=second_headers,
                files={"file": ("test.yaml", OPENAPI_YAML, "application/yaml")},
            )
            assert other_user_upload.status_code == 201, other_user_upload.text

            invalid_extension = client.post(
                "/api/specifications/upload",
                headers=first_headers,
                files={"file": ("invalid.txt", "some text", "text/plain")},
            )
            assert invalid_extension.status_code == 400

            empty_upload = client.post(
                "/api/specifications/upload",
                headers=first_headers,
                files={"file": ("empty.yaml", "", "application/yaml")},
            )
            assert empty_upload.status_code == 400

            listing = client.get(
                "/api/specifications",
                headers=first_headers,
            )
            assert listing.status_code == 200, listing.text
            assert listing.json()["count"] == 1

    finally:
        first_user = db.query(User).filter(User.email == first_email).first()
        second_user = db.query(User).filter(User.email == second_email).first()

        user_ids = [
            user.id for user in (first_user, second_user) if user is not None
        ]

        if user_ids:
            db.query(ApiSpecification).filter(
                ApiSpecification.user_id.in_(user_ids)
            ).delete(synchronize_session=False)

            for user in (first_user, second_user):
                if user is not None:
                    db.delete(user)

            db.commit()

        db.close()
        app.state.components = None

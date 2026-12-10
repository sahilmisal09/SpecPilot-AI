from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Depends
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.database.models import User, Conversation, Message, ApiSpecification
from app.services.application_factory import create_application_components
from app.api.conversations import router as conversations_router
from app.api.auth import router as auth_router
from app.api.specifications import router as specifications_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.components = create_application_components()
    yield
    app.state.components = None


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered API Documentation & Developer Assistant",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)


class QuestionRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=20)
    conversation_id: int | None = Field(default=None, gt=0)
    specification_id: str | None = Field(default=None, min_length=36, max_length=36)


class AgentRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    method: str = Field(default="", max_length=10)
    conversation_id: int | None = Field(default=None, gt=0)


def get_components(request: Request):
    components = getattr(request.app.state, "components", None)
    if components is None:
        raise HTTPException(
            status_code=503,
            detail="Application services are not initialized.",
        )
    return components


def get_or_create_conversation(
    db: Session,
    current_user: User,
    conversation_id: int | None,
    query: str,
):
    if conversation_id is not None:
        conversation = db.get(Conversation, conversation_id)

        if conversation is None or conversation.user_id != current_user.id:
            raise HTTPException(status_code=404, detail="Conversation not found.")

        return conversation

    conversation = Conversation(
        title=query[:255],
        user_id=current_user.id,
    )
    db.add(conversation)
    db.flush()
    return conversation


def save_message(db: Session, conversation_id: int, role: str, content: str):
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
    )
    db.add(message)


@app.get("/")
def home():
    return {"message": "Welcome to SpecPilot AI!"}


@app.get("/health")
def health_check(request: Request):
    initialized = getattr(request.app.state, "components", None) is not None
    return {
        "status": "healthy" if initialized else "initializing",
        "components_initialized": initialized,
    }


@app.get("/health/database")
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"database": "connected", "status": "healthy"}
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed.",
        ) from exc


@app.get("/api/endpoints")
def list_endpoints(request: Request):
    components = get_components(request)
    return {
        "count": len(components.endpoints),
        "endpoints": components.endpoints,
    }


@app.post("/api/ask")
def ask_documentation(
    payload: QuestionRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    components = get_components(request)

    try:
        conversation = get_or_create_conversation(
            db, current_user, payload.conversation_id, payload.query
        )

        save_message(db, conversation.id, "user", payload.query)

        if payload.specification_id:
            selected_specification = db.get(
                ApiSpecification,
                payload.specification_id,
            )

            if (
                selected_specification is None
                or selected_specification.user_id != current_user.id
            ):
                raise HTTPException(
                    status_code=404,
                    detail="API specification not found.",
                )

            retrieval_filter = {
                "$and": [
                    {"specification_id": {"$eq": payload.specification_id}},
                    {"user_id": {"$eq": str(current_user.id)}},
                ]
            }
        else:
            retrieval_filter = {
                "$and": [
                    {"source": {"$eq": "data/sample_openapi.yaml"}},
                    {"type": {"$eq": "openapi_endpoint"}},
                ]
            }

        result = components.rag_service.answer(
            payload.query,
            top_k=payload.top_k,
            where=retrieval_filter,
        )

        answer = result.get("answer", "") if isinstance(result, dict) else str(result)
        save_message(db, conversation.id, "assistant", str(answer))

        db.commit()

        if isinstance(result, dict):
            return {**result, "conversation_id": conversation.id}

        return {"answer": answer, "conversation_id": conversation.id}

    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Documentation query failed.",
        ) from exc


@app.post("/api/agent")
def run_agent(
    payload: AgentRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    components = get_components(request)

    try:
        conversation = get_or_create_conversation(
            db, current_user, payload.conversation_id, payload.query
        )

        save_message(db, conversation.id, "user", payload.query)

        result = components.agent.invoke({
            "query": payload.query,
            "method": payload.method,
        })

        answer = str(result.get("answer", ""))
        save_message(db, conversation.id, "assistant", answer)

        db.commit()

        return {
            "answer": answer,
            "selected_tool": result.get("selected_tool", ""),
            "conversation_id": conversation.id,
        }

    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Agent request failed.",
        ) from exc


app.include_router(conversations_router)
app.include_router(auth_router)
app.include_router(specifications_router)


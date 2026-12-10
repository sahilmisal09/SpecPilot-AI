import hashlib
import json
import uuid
from pathlib import Path

import yaml
from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from openapi_spec_validator import validate
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.database.models import ApiSpecification, User
from app.ingestion.endpoint_extractor import EndpointExtractor

router = APIRouter(prefix="/api/specifications", tags=["Specifications"])

MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".json", ".yaml", ".yml"}


@router.post("/upload", status_code=201)
async def upload_specification(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JSON and YAML files are supported.",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit.",
        )

    try:
        decoded_content = content.decode("utf-8")

        if extension == ".json":
            specification = json.loads(decoded_content)
        else:
            specification = yaml.safe_load(decoded_content)

        if not isinstance(specification, dict):
            raise ValueError("Specification must be a JSON or YAML object.")

        validate(specification)

    except (UnicodeDecodeError, json.JSONDecodeError, yaml.YAMLError, ValueError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid specification: {exc}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="OpenAPI specification validation failed.",
        ) from exc
    finally:
        await file.close()

    content_hash = hashlib.sha256(content).hexdigest()

    existing_specification = db.scalar(
        select(ApiSpecification.id).where(
            ApiSpecification.user_id == current_user.id,
            ApiSpecification.content_hash == content_hash,
        )
    )

    if existing_specification:
        raise HTTPException(
            status_code=409,
            detail="This specification has already been uploaded.",
        )

    endpoints = EndpointExtractor.extract(specification)

    if not endpoints:
        raise HTTPException(
            status_code=400,
            detail="The OpenAPI specification contains no supported endpoints.",
        )

    components = getattr(request.app.state, "components", None)

    if components is None:
        raise HTTPException(
            status_code=503,
            detail="Application services are not initialized.",
        )

    specification_id = str(uuid.uuid4())
    user_id = str(current_user.id)

    documents = []
    ids = []
    metadatas = []

    for index, endpoint in enumerate(endpoints):
        method = endpoint["method"]
        path = endpoint["path"]

        document = (
            "API Endpoint Documentation\n"
            f"HTTP Method: {method}\n"
            f"Path: {path}\n"
            "Details:\n"
            + json.dumps(endpoint, indent=2, default=str)
        )

        documents.append(document)
        ids.append(f"spec_{specification_id}_{index}")
        metadatas.append({
            "source": filename,
            "type": "openapi_endpoint",
            "method": method,
            "path": path,
            "summary": str(endpoint.get("summary", "")),
            "user_id": user_id,
            "specification_id": specification_id,
        })

    inserted_ids = []

    try:
        embeddings = components.embedding_generator.generate(documents)

        if len(embeddings) != len(documents):
            raise ValueError("Embedding count does not match endpoint count.")

        components.vector_store.add(
            ids=ids,
            texts=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        inserted_ids = ids

        record = ApiSpecification(
            id=specification_id,
            user_id=current_user.id,
            filename=filename,
            content_hash=content_hash,
            openapi_version=str(specification.get("openapi", "unknown")),
            endpoint_count=len(endpoints),
        )

        db.add(record)
        db.commit()

    except Exception as exc:
        db.rollback()

        if inserted_ids:
            try:
                components.vector_store.delete(ids=inserted_ids)
            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail="Specification indexing failed. Please try again.",
        ) from exc

    return {
        "message": "OpenAPI specification uploaded and indexed successfully.",
        "specification_id": specification_id,
        "filename": filename,
        "openapi_version": specification.get("openapi"),
        "endpoint_count": len(endpoints),
    }

@router.get("")
def list_specifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    specifications = db.scalars(
        select(ApiSpecification)
        .where(ApiSpecification.user_id == current_user.id)
        .order_by(ApiSpecification.created_at.desc())
    ).all()

    return {
        "count": len(specifications),
        "specifications": [
            {
                "id": item.id,
                "filename": item.filename,
                "openapi_version": item.openapi_version,
                "endpoint_count": item.endpoint_count,
                "created_at": item.created_at.isoformat(),
            }
            for item in specifications
        ],
    }

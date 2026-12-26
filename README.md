# SpecPilot AI 🚀

### AI-Powered API Documentation & Developer Assistant

## 🚀 Live Application

| Component | Live URL |
|---|---|
| Frontend Application | [Launch SpecPilot AI](https://specpilot-ai-mm3gxoixbzgbnvlawoygtq.streamlit.app/) |
| Backend API | [Open Backend](https://specpilot-ai-backend.onrender.com) |
| API Health Check | [Check Backend Status](https://specpilot-ai-backend.onrender.com/health) |
| Interactive API Documentation | [Swagger UI](https://specpilot-ai-backend.onrender.com/docs) |

SpecPilot AI is an AI-powered developer assistant that helps developers understand API specifications, explore endpoints, search API documentation, and get programming assistance through a conversational interface.

Upload and work with API documentation using an AI-assisted workflow powered by Retrieval-Augmented Generation (RAG) and intelligent agents.

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql)](https://www.postgresql.org/)

---

## 🌟 Overview

Working with large API specifications can be time-consuming. Developers often need to search through documentation, understand endpoints, and write integration code manually.

SpecPilot AI aims to simplify this workflow by combining API documentation processing, semantic retrieval, and AI-powered assistance in one application.

## ✨ Features

- **API Specification Ingestion:** Work with OpenAPI/Swagger specifications.
- **Documentation Q&A:** Ask natural-language questions about API documentation using RAG.
- **Endpoint Explorer:** Discover and explore available API endpoints.
- **AI Agent Assistant:** Route developer queries to specialized tools.
- **Python Code Generation:** Get Python code assistance for API-related tasks.
- **API Error Analysis:** Analyze API errors with AI assistance.
- **User Authentication:** Register and log in securely.
- **Conversation History:** Persist conversations and messages.
- **Specification Management:** Store and manage uploaded API specifications.
- **Vector Search:** Retrieve relevant documentation using vector embeddings.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| LLM | Google Gemini |
| AI Orchestration | LangGraph, LangChain |
| RAG | Document Chunking, Embeddings, Retrieval |
| Database | PostgreSQL, SQLAlchemy |
| Vector Database | pgvector, Chroma |
| Authentication | JWT, Argon2 |
| Validation | Pydantic |
| Migrations | Alembic |
| Deployment | Render, Neon, Streamlit Community Cloud |
| Containerization | Docker |

## 🏗️ Architecture

```mermaid
flowchart TD
    A[Developer] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[Authentication]
    C --> E[API Services]
    E --> F[Document Ingestion]
    F --> G[Chunking and Embeddings]
    G --> H[Vector Store]
    E --> I[RAG Service]
    E --> J[LangGraph Agent]
    I --> H
    J --> K[Specialized AI Tools]
    K --> L[Gemini LLM]
    I --> L
    C --> M[(PostgreSQL Database)]
    H --> N[(pgvector / Chroma)]
```

## 🧠 How It Works

1. A developer uploads or selects an API specification.
2. The backend processes the specification and extracts useful API information.
3. Documentation is prepared for retrieval using chunking and embeddings.
4. The RAG pipeline retrieves relevant documentation for a user's question.
5. The AI agent can route requests to specialized tools such as documentation search, endpoint exploration, Python code generation, and API error analysis.
6. The application returns an answer through the Streamlit interface.
7. Conversations and relevant application data are persisted in the database.

## 📁 Project Structure

```text
SpecPilot-AI/
│
├── app/
│   ├── agents/              # AI agent orchestration and tools
│   ├── api/                 # FastAPI route modules
│   ├── core/                # Configuration and security
│   ├── database/            # Models and database connection
│   ├── embeddings/           # Embedding generation
│   ├── ingestion/            # Document and OpenAPI processing
│   ├── llm/                  # Gemini provider
│   ├── rag/                  # RAG context building
│   ├── retrieval/            # Document retrieval
│   ├── schemas/              # Data validation schemas
│   ├── services/             # Application and RAG services
│   └── vectorstore/          # Vector store implementations
│
├── frontend/
│   ├── components/           # Streamlit UI components
│   ├── services/             # Backend API client
│   └── app.py                # Frontend entry point
│
├── migrations/               # Alembic database migrations
├── tests/                    # Automated tests
├── data/                     # Sample documentation and API spec
│
├── .github/workflows/        # CI workflow
├── Dockerfile
├── Dockerfile.cloud
├── docker-compose.yml
├── requirements.txt
├── requirements-cloud.txt
├── requirements-frontend.txt
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.13
- Git
- PostgreSQL for the local PostgreSQL configuration
- Google Gemini API key for Gemini-powered functionality

### 1. Clone the repository

```bash
git clone https://github.com/sahilmisal09/SpecPilot-AI.git
cd SpecPilot-AI
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add the required configuration:

```env
APP_NAME=SpecPilot AI
APP_VERSION=1.0.0
DEBUG=False

GEMINI_API_KEY=your_gemini_api_key
DATABASE_URL=your_database_connection_url
JWT_SECRET_KEY=your_secure_random_secret

JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

VECTOR_STORE_BACKEND=chroma
EMBEDDING_BACKEND=local
EMBEDDING_DIMENSIONS=384
```

Replace the placeholder values with your own configuration. Never commit `.env` or expose API keys, passwords, or JWT secrets.

The cloud deployment uses PostgreSQL with pgvector and Gemini embeddings. Its backend configuration is supplied through the deployment environment.

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

Backend (local): `http://localhost:8000`

Interactive API documentation (local): `http://localhost:8000/docs`

### 7. Start the Streamlit frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Frontend (local): `http://localhost:8501`

## ☁️ Deployment

SpecPilot AI supports separate backend and frontend deployments.

### Backend
- Platform: Render
- Database: Neon PostgreSQL
- Containerization: Docker

Backend is deployed on Render and uses Neon PostgreSQL with pgvector.

Live Backend: https://specpilot-ai-backend.onrender.com

### Frontend
The Streamlit frontend is deployed on Streamlit Community Cloud.

Live Frontend: https://specpilot-ai-mm3gxoixbzgbnvlawoygtq.streamlit.app/

The frontend communicates with the deployed backend through the
`BACKEND_API_URL` configuration.

### Production API Links
- API Documentation: https://specpilot-ai-backend.onrender.com/docs
- Health Check: https://specpilot-ai-backend.onrender.com/health

### Local Development
- API Documentation: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`


## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Application health |
| GET | `/health/database` | Database health |
| GET | `/api/endpoints` | List available endpoints |
| POST | `/api/ask` | Ask questions about API documentation |
| POST | `/api/agent` | Run the AI agent assistant |

Authentication and additional application routes are available through the API documentation.

Explore all available routes in the local Swagger UI at `http://localhost:8000/docs` when the backend is running.

## 🧪 Testing

Run the full automated test suite:

```bash
python -m pytest -q
```

Run the agent orchestrator tests:

```bash
python -m pytest tests/test_orchestrator.py -q
```

The current automated test suite passes all **56 tests**.

## 🔐 Security Notes

- Keep API keys and database credentials in environment variables.
- Never commit `.env` or deployment secrets.
- Use a strong, unique JWT secret.
- Keep production debug settings disabled.
- Do not publish database connection strings or authentication tokens.

## 🛣️ Future Improvements

Potential areas for future development:

- Expand agent evaluation and response quality testing.
- Expand supported API documentation formats.
- Add more programming-language code generation options.
- Improve retrieval quality and evaluation.
- Add monitoring, logging, and performance improvements.
- Expand automated integration and deployment testing.

## 👨‍💻 Author

**Sahil Misal**

Aspiring Software Engineer | Backend & AI Application Development

- GitHub: https://github.com/sahilmisal09
- Project: https://github.com/sahilmisal09/SpecPilot-AI

## 📄 License

This project currently has no confirmed license. Add a LICENSE file if you decide to publish it under an open-source license.

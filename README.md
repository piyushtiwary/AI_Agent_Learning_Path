# Multi-Agent AI Learning Path Generator

An open-source EdTech platform starter that generates structured course pages for any topic.

## What This Project Does

Given input such as:

- Topic: `Gradient Descent`
- Level: `Beginner`
- Goal: `Machine Learning`

The system generates:

- Ordered modules (learning path)
- Section explanations and examples
- Code snippets
- YouTube and article resources
- Quiz questions (MCQ, short answer, coding)
- Optional concept graph payload

## Tech Stack (Free and Open Source)

- Backend: `FastAPI`, `Pydantic`, `httpx`
- Multi-agent orchestration: modular Python agents (LangChain-ready extension points)
- LLM support: `Groq` (free tier) by default, with optional local `Ollama` fallback
- Retrieval layer: `Chroma` or `FAISS` with HuggingFace sentence-transformer embeddings
- Persistence layer: `SQLAlchemy` with `SQLite` default, `PostgreSQL` support
- Frontend: `React` + `Vite`

## Repository Structure

```text
backend/
  agents/
    planner_agent.py
    resource_agent.py
    content_agent.py
    assessment_agent.py
    knowledge_graph_agent.py
  services/
    llm_service.py
    youtube_service.py
    search_service.py
    rag_service.py
    cache_service.py
  models/
    course_schema.py
  api/
    course_routes.py
  core/
    pipeline.py
  config/
    settings.py
  main.py

frontend/
  src/
    components/
    pages/
    services/
    styles/
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload
```

Backend API:

- `POST http://127.0.0.1:8000/api/generate-course`
- `GET http://127.0.0.1:8000/api/health`
- `GET http://127.0.0.1:8000/api/courses/recent`

### Persistence and RAG Configuration

- SQLite default: `DATABASE_URL=sqlite:///./learning_paths.db`
- PostgreSQL example: `DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/learning_path_db`
- Chroma mode: `VECTOR_STORE_PROVIDER=chroma`
- FAISS mode: `VECTOR_STORE_PROVIDER=faiss`
- Paths: `CHROMA_PATH`, `FAISS_PATH`

### LLM Configuration

- Default provider: `LLM_PROVIDER=groq`
- Required for Groq: `GROQ_API_KEY`
- Default Groq model: `GROQ_MODEL=llama-3.1-8b-instant`
- Optional local mode: set `LLM_PROVIDER=ollama` and run local Ollama

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend app: `http://127.0.0.1:5173`

## API Contract

Request:

```json
{
  "topic": "Gradient Descent",
  "level": "Beginner",
  "goal": "Machine Learning"
}
```

Response includes:

- `title`
- `sections[]`
- `quiz[]`
- `knowledge_graph`

## Current Implementation Status

Implemented:

- Modular multi-agent flow
- Structured schema-driven output
- Free-resource retrieval integration points
- Full document ingestion + retrieval with configurable Chroma/FAISS backend
- Persistent course storage with SQLAlchemy (SQLite/PostgreSQL)
- Dynamic React course renderer
- In-memory caching for repeated requests

Partial / TODO:

- Streaming generation and background task queue
- Authentication and progress tracking

## Notes

- If no YouTube API key is provided, the system returns direct search links as fallback.
- If provider credentials or endpoint are unavailable, default structured content is returned to keep the platform usable.

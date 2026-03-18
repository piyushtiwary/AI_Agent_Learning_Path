# System Architecture

## Domain

- Industry: EdTech
- Problem: learning resources are scattered and inconsistent
- Solution: automated structured learning path generation via cooperating agents

## High-Level Flow

```text
User Input
   -> Learning Planner Agent
   -> Resource Finder Agent
   -> Content Generator Agent
   -> Assessment Agent
   -> Knowledge Graph Agent (optional)
   -> Frontend Renderer
```

## Agent Responsibilities

1. Learning Planner Agent

- Input: topic, skill level, learning goal
- Output: ordered module titles
- Rule: progression from fundamentals to applications

1. Resource Finder Agent

- Input: topic + module
- Output: educational videos and article links
- Sources: YouTube API (or fallback links), Wikipedia API, DuckDuckGo query links

1. Content Generator Agent

- Input: topic + module + level + retrieved context
- Output: explanation, examples, snippets, practice questions
- Format: strict structured JSON

1. Assessment Agent

- Input: topic + module list + level
- Output: mixed quiz set (MCQ, short answer, coding)

1. Knowledge Graph Agent

- Input: topic + module list
- Output: graph nodes and edges for concept map rendering

## Backend Composition

- `core/pipeline.py`: orchestrates agent sequence and caching
- `models/course_schema.py`: Pydantic contract for API input/output
- `api/course_routes.py`: HTTP endpoints
- `services/*.py`: infrastructure adapters for LLM/search/video/retrieval/cache/storage
- `db/*.py`: SQLAlchemy models and table base for persisted course objects

## Persistence Strategy

- Database abstraction via SQLAlchemy in `services/storage_service.py`
- Default engine: SQLite (`DATABASE_URL=sqlite:///./learning_paths.db`)
- Production option: PostgreSQL (`postgresql+psycopg://...`)
- Pipeline lookup order: in-memory cache -> persistent DB -> generate -> save

## RAG Strategy

- Embeddings: HuggingFace sentence-transformers (local open model)
- Vector stores: Chroma (persistent collection) or FAISS (local index files)
- Ingestion points:
- Planner context (topic/goal/modules)
- Resource metadata per module (video/article context)
- Retrieval: similarity search used by Content Generator Agent for section grounding

## Frontend Composition

- `CoursePage`: topic form + generated course shell
- `Sidebar`: module navigation
- `CourseSection`: explanation/examples/code/resources view
- `Quiz`: renders mixed question types

## Scalability Design

- Agent interfaces isolate business logic for independent scaling
- Cache key strategy avoids repeated generation for same user intent
- Service adapters support future migration to queues or microservices
- RAG service abstraction allows swapping Chroma/FAISS without API changes

## Future Extensions

- User profiles and progress tracking
- Saved courses and versioning
- Personalized path generation from learner history
- Graph visualization via React Flow or Cytoscape
- Background jobs with Celery/RQ + Redis

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Multi-Agent AI Learning Path Generator"
    app_version: str = "0.1.0"
    environment: str = "dev"

    # LLM provider config
    llm_provider: str = "groq"

    # Groq (free tier available)
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"

    # Ollama fallback / local option
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"

    # External free APIs
    youtube_api_key: str = ""

    # RAG
    chroma_path: str = "./.chroma"
    faiss_path: str = "./.faiss"
    vector_store_provider: str = "faiss"
    rag_collection_name: str = "learning-path-documents"
    rag_top_k: int = 4
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Persistence
    database_url: str = "sqlite:///./learning_paths.db"

    # Runtime
    cache_ttl_seconds: int = 3600

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

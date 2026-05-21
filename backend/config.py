import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    # LLM Provider
    LLM_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"

    # Embedding & Reranker models
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    RERANKER_MODEL: str = "BAAI/bge-reranker-base"

    # ChromaDB
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    CHROMA_COLLECTION_NAME: str = "documents"

    # Retrieval settings
    VECTOR_SEARCH_TOP_K: int = 50
    RERANKER_TOP_K: int = 5
    RERANKER_MIN_SCORE: float = 0.01

    # Chunking
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 64

    # Memory
    MEMORY_WINDOW_K: int = 5
    SESSION_TIMEOUT_MINUTES: int = 30

    # API
    FASTAPI_HOST: str = "0.0.0.0"
    FASTAPI_PORT: int = 8000
    MAX_UPLOAD_SIZE_MB: int = 50
    CORS_ORIGINS: List[str] = ["http://localhost:5173"]

    # Evaluation
    EVAL_CONTEXT_PRECISION_TARGET: float = 0.80
    EVAL_FAITHFULNESS_TARGET: float = 0.90
    EVAL_RELEVANCE_TARGET: float = 0.80
    EVAL_RECALL_TARGET: float = 0.75

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

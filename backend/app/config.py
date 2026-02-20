"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    # Application
    APP_NAME: str = "Legal RAG System"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str = "postgresql://legalrag_user:legalrag_password@localhost:5432/legalrag_db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # PostgreSQL pgvector Configuration
    PGVECTOR_INDEX_TYPE: str = "hnsw"
    PGVECTOR_HNSW_M: int = 16
    PGVECTOR_HNSW_EF_CONSTRUCTION: int = 64
    PGVECTOR_HNSW_EF_SEARCH: int = 64
    PGVECTOR_IVFFLAT_LISTS: int = 100
    PGVECTOR_IVFFLAT_PROBES: int = 10

    # JWT Authentication
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Google OAuth2
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/auth/google/callback"
    GOOGLE_WORKSPACE_DOMAIN: Optional[str] = None

    # LLM Configuration
    LLM_PROVIDER: str = "ollama"
    LLM_BASE_URL: str = "http://ollama:11434"
    LLM_MODEL_NAME: str = "saullm-7b"
    LLM_TEMPERATURE: float = 0.2
    LLM_CONTEXT_WINDOW: int = 16384
    LLM_MAX_TOKENS: int = 2048

    # OpenAI API (Optional)
    USE_OPENAI_LLM: bool = False
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4-turbo-preview"

    # Embeddings Configuration
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-mpnet-base-v2"
    EMBEDDING_DIMENSION: int = 768
    USE_OPENAI_EMBEDDINGS: bool = False
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-large"
    OPENAI_EMBEDDING_DIMENSION: int = 1536

    # Re-ranking Configuration
    RERANKER_MODEL_NAME: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    USE_COHERE_RERANK: bool = False
    COHERE_API_KEY: Optional[str] = None
    COHERE_RERANK_MODEL: str = "rerank-english-v3.0"

    # Hybrid Search Weights
    HYBRID_SEARCH_VECTOR_WEIGHT: float = 0.6
    HYBRID_SEARCH_METADATA_WEIGHT: float = 0.3
    HYBRID_SEARCH_FULLTEXT_WEIGHT: float = 0.1

    # Retrieval Configuration
    RETRIEVAL_TOP_K: int = 50
    RETRIEVAL_TOP_N: int = 10
    RETRIEVAL_CONFIDENCE_THRESHOLD: float = 0.7

    # Document Storage
    DOCUMENT_STORAGE_PATH: str = "/data/documents"
    DOCUMENT_MAX_SIZE_MB: int = 50
    DOCUMENT_ENCRYPTION_ENABLED: bool = False
    DOCUMENT_ENCRYPTION_KEY: Optional[str] = None

    # Google Drive Sync (Optional)
    ENABLE_GOOGLE_DRIVE_SYNC: bool = False
    GOOGLE_DRIVE_FOLDER_ID: Optional[str] = None

    # Privacy Configuration
    PRIVACY_MODE: str = "standard"  # strict, standard, permissive
    BLOCK_OUTBOUND_CONNECTIONS: bool = False
    DISABLE_TELEMETRY: bool = True

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60

    # Security
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"
    CORS_ENABLED: bool = True

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

"""Application configuration loaded from environment variables."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Central configuration for SchemeSaathi backend and ingestion."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    groq_timeout_seconds: float = 20.0
    groq_max_tokens: int = 1024
    groq_temperature: float = 0.1
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

    api_host: str = "0.0.0.0" if os.getenv("PORT") else "127.0.0.1"
    api_port: int = int(os.getenv("PORT", os.getenv("API_PORT", "8000")))
    backend_url: str = "http://127.0.0.1:8000"
    cors_allowed_origins: str = "http://localhost:8501,http://127.0.0.1:8501"

    sqlite_db_path: Path = PROJECT_ROOT / "data" / "processed" / "schemesaathi.db"
    vector_store_dir: Path = PROJECT_ROOT / "data" / "vector_store"
    raw_documents_dir: Path = PROJECT_ROOT / "data" / "raw_documents"
    metadata_manifest_path: Path = PROJECT_ROOT / "data" / "metadata" / "schemes_manifest.json"
    excluded_audit_path: Path = PROJECT_ROOT / "data" / "metadata" / "excluded_schemes_audit.json"

    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k_retrieval: int = 5

    def resolve_path(self, path: Path) -> Path:
        """Resolve relative paths against PROJECT_ROOT."""
        return path if path.is_absolute() else (PROJECT_ROOT / path).resolve()

    def get_cors_origins(self) -> list[str]:
        """Parse comma-separated CORS origins from CORS_ALLOWED_ORIGINS."""
        raw = (self.cors_allowed_origins or "").strip()
        if not raw:
            return ["http://localhost:8501", "http://127.0.0.1:8501"]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()

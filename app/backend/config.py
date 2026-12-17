"""Application configuration loaded from environment variables."""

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

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

    api_host: str = "127.0.0.1"
    api_port: int = 8000
    backend_url: str = "http://127.0.0.1:8000"

    sqlite_db_path: Path = PROJECT_ROOT / "data" / "processed" / "schemesaathi.db"
    vector_store_dir: Path = PROJECT_ROOT / "data" / "vector_store"
    raw_documents_dir: Path = PROJECT_ROOT / "data" / "raw_documents"
    metadata_manifest_path: Path = PROJECT_ROOT / "data" / "metadata" / "schemes_manifest.json"

    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k_retrieval: int = 5

    def resolve_path(self, path: Path) -> Path:
        """Resolve relative paths against PROJECT_ROOT."""
        return path if path.is_absolute() else (PROJECT_ROOT / path).resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()

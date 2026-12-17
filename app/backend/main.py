"""FastAPI entrypoint for SchemeSaathi backend."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.backend.api.routes import get_retrieval_service, router
from app.backend.config import get_settings
from app.backend.database.db import init_db
from app.backend.database.seed import seed_database

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite schema, sync active verified manifest, and warm FAISS metadata."""
    settings = get_settings()
    db_path = settings.resolve_path(settings.sqlite_db_path)
    init_db(db_path)
    manifest_path = settings.resolve_path(settings.metadata_manifest_path)
    if manifest_path.exists():
        seed_database(manifest_path=manifest_path, db_path=db_path, reset=True)
    try:
        get_retrieval_service().load()
    except Exception as exc:
        logger.warning("Could not preload FAISS vector store at startup: %s", exc)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="SchemeSaathi API",
        description=(
            "Backend REST API for SchemeSaathi: deterministic rule-based government scheme "
            "eligibility assessment and document-grounded RAG assistant."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.get_cors_origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    app.include_router(router)
    return app


app = create_app()

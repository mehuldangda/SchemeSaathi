"""End-to-end PDF document ingestion script: extract -> clean -> chunk -> embed -> FAISS index."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import faiss

from app.backend.config import PROJECT_ROOT, get_settings
from app.ingestion.chunking import chunk_segments
from app.ingestion.embeddings import get_embedding_model
from app.ingestion.extractors.pdf_extractor import extract_pdf_pages

logger = logging.getLogger(__name__)


def build_vector_index(
    manifest_path: Path | None = None,
    vector_store_dir: Path | None = None,
    embedding_model_name: str | None = None,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> dict[str, Any]:
    """Ingest verified official PDFs from the manifest and persist FAISS + chunk metadata."""
    settings = get_settings()
    manifest_file = settings.resolve_path(manifest_path or settings.metadata_manifest_path)
    out_dir = settings.resolve_path(vector_store_dir or settings.vector_store_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    model_name = embedding_model_name or settings.embedding_model
    c_size = chunk_size or settings.chunk_size
    c_overlap = chunk_overlap or settings.chunk_overlap

    if not manifest_file.exists():
        raise FileNotFoundError(f"Scheme manifest not found: {manifest_file}")

    manifest_data = json.loads(manifest_file.read_text(encoding="utf-8"))
    schemes = [
        s for s in manifest_data.get("schemes", []) if s.get("verification_status") == "verified"
    ]

    all_chunks: list[dict[str, Any]] = []
    doc_diagnostics: list[dict[str, Any]] = []

    for scheme in schemes:
        scheme_id = scheme["scheme_id"]
        scheme_name = scheme["scheme_name"]
        department = scheme["responsible_department"]
        state = scheme["state"]
        gov_level = scheme["government_level"]

        for doc_meta in scheme.get("source_documents", []):
            rel_path = Path(doc_meta["local_file_path"])
            doc_path = rel_path if rel_path.is_absolute() else (PROJECT_ROOT / rel_path)
            if not doc_path.exists():
                logger.warning("Skipping missing raw document: %s", doc_path)
                doc_diagnostics.append(
                    {
                        "document_id": doc_meta["document_id"],
                        "status": "missing_file",
                        "path": str(doc_path),
                    }
                )
                continue

            if doc_path.suffix.lower() != ".pdf":
                logger.warning("Skipping non-PDF file in active corpus: %s", doc_path)
                continue

            segments, diag = extract_pdf_pages(doc_path)
            base_metadata = {
                "document_id": doc_meta["document_id"],
                "scheme_id": scheme_id,
                "scheme_name": scheme_name,
                "government_level": gov_level,
                "source_document": doc_meta["source_document_name"],
                "source_type": doc_meta["source_type"],
                "official_source_url": doc_meta["official_source_url"],
                "department": department,
                "state": state,
                "document_date": doc_meta.get("publication_or_revision_date")
                or doc_meta.get("date_last_verified"),
            }
            chunks = chunk_segments(
                segments=segments,
                base_metadata=base_metadata,
                chunk_size=c_size,
                chunk_overlap=c_overlap,
            )
            for ch in chunks:
                ch["government_level"] = gov_level
            all_chunks.extend(chunks)
            diag["document_id"] = doc_meta["document_id"]
            diag["scheme_id"] = scheme_id
            diag["chunks_created"] = len(chunks)
            doc_diagnostics.append(diag)

    if not all_chunks:
        raise RuntimeError("No text chunks were extracted from any official PDF in the manifest.")

    embedder = get_embedding_model(model_name)
    texts_to_embed = [
        f"Scheme: {c['scheme_name']} | Level: {c.get('government_level', '')} | State: {c['state']}\n{c['text']}"
        for c in all_chunks
    ]
    vectors = embedder.embed_texts(texts_to_embed)
    dimension = vectors.shape[1]

    index = faiss.IndexFlatIP(dimension)
    index.add(vectors)

    faiss_path = out_dir / "index.faiss"
    chunks_path = out_dir / "chunks_metadata.json"
    summary_path = out_dir / "index_manifest.json"

    faiss.write_index(index, str(faiss_path))
    chunks_path.write_text(json.dumps(all_chunks, ensure_ascii=False, indent=2), encoding="utf-8")

    build_summary = {
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "embedding_model": model_name,
        "dimension": int(dimension),
        "chunk_size": c_size,
        "chunk_overlap": c_overlap,
        "total_schemes_in_manifest": len(schemes),
        "total_documents_processed": len(doc_diagnostics),
        "total_chunks": len(all_chunks),
        "documents": doc_diagnostics,
    }
    summary_path.write_text(json.dumps(build_summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return build_summary


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    summary = build_vector_index()
    print(
        f"Built FAISS index with {summary['total_chunks']} chunks across "
        f"{summary['total_schemes_in_manifest']} verified schemes "
        f"({summary['total_documents_processed']} PDFs, dim={summary['dimension']})."
    )

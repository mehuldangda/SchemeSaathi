"""LangChain text chunking that strictly preserves page numbers and source metadata."""

from __future__ import annotations

from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.ingestion.extractors.pdf_extractor import ExtractedSegment


def chunk_segments(
    segments: list[ExtractedSegment],
    base_metadata: dict[str, Any],
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> list[dict[str, Any]]:
    """Split extracted segments into overlapping chunks while preserving page and section metadata.

    Each segment (PDF page or HTML section) is split independently so page_number
    never blurs across page boundaries.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", "। ", " ", ""],
    )

    chunks: list[dict[str, Any]] = []
    doc_id = base_metadata.get("document_id", base_metadata.get("scheme_id", "doc"))
    chunk_counter = 0

    for seg in segments:
        if not seg.text.strip():
            continue
        pieces = splitter.split_text(seg.text)
        for piece in pieces:
            cleaned_piece = piece.strip()
            if len(cleaned_piece) < 30:
                continue
            chunk_counter += 1
            chunks.append(
                {
                    "chunk_id": f"{doc_id}_c{chunk_counter:04d}",
                    "text": cleaned_piece,
                    "scheme_id": base_metadata["scheme_id"],
                    "scheme_name": base_metadata["scheme_name"],
                    "source_document": base_metadata["source_document"],
                    "source_type": base_metadata["source_type"],
                    "official_source_url": base_metadata["official_source_url"],
                    "page_number": seg.page_number,
                    "section": seg.section,
                    "department": base_metadata["department"],
                    "state": base_metadata["state"],
                    "document_date": base_metadata.get("document_date"),
                }
            )

    return chunks

"""PyMuPDF-based PDF text extractor that strictly preserves 1-based page numbers."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pymupdf

from app.ingestion.cleaner import clean_extracted_text

logger = logging.getLogger(__name__)


@dataclass
class ExtractedSegment:
    """A single page (PDF) or section (HTML) extracted from an official document."""

    text: str
    page_number: Optional[int]
    section: Optional[str]


def _detect_heading(text: str) -> Optional[str]:
    """Extract a short candidate heading from the top lines of a page."""
    for line in text.splitlines()[:5]:
        stripped = line.strip()
        if 4 <= len(stripped) <= 100 and not stripped.endswith("."):
            return stripped
    return None


def extract_pdf_pages(pdf_path: Path) -> tuple[list[ExtractedSegment], dict]:
    """Extract cleaned text per page from a PDF file using PyMuPDF.

    Returns:
        (segments, diagnostics) where diagnostics records page count and empty/scanned page count.
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    segments: list[ExtractedSegment] = []
    empty_pages: list[int] = []
    total_pages = 0

    with pymupdf.open(pdf_path) as doc:
        total_pages = len(doc)
        for page_index in range(total_pages):
            page_number = page_index + 1
            page = doc[page_index]
            raw_text = page.get_text("text") or ""
            cleaned = clean_extracted_text(raw_text)
            if len(cleaned) < 20:
                empty_pages.append(page_number)
                continue
            segments.append(
                ExtractedSegment(
                    text=cleaned,
                    page_number=page_number,
                    section=_detect_heading(cleaned),
                )
            )

    diagnostics = {
        "file": str(pdf_path),
        "total_pages": total_pages,
        "extracted_pages": len(segments),
        "empty_or_scanned_pages": empty_pages,
    }
    if empty_pages and len(empty_pages) == total_pages:
        logger.warning("PDF appears to be scanned/image-only with no extractable text: %s", pdf_path)

    return segments, diagnostics

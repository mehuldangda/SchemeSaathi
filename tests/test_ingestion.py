"""Tests for PDF extraction, scanned-PDF detection, text cleaning, and page-preserving chunking."""

from __future__ import annotations

from pathlib import Path

import pymupdf

from app.backend.config import PROJECT_ROOT
from app.ingestion.chunking import chunk_segments
from app.ingestion.cleaner import clean_extracted_text
from app.ingestion.extractors.pdf_extractor import ExtractedSegment, extract_pdf_pages


def test_cleaner_preserves_currency_and_formatting() -> None:
    raw = "  PM-USP   CSSS  Scholarship \x00 Guidelines  \n\n\n\n  ₹ 12,000/-  per annum  "
    cleaned = clean_extracted_text(raw)
    assert "PM-USP CSSS Scholarship Guidelines" in cleaned
    assert "₹ 12,000/- per annum" in cleaned
    assert "\x00" not in cleaned


def test_official_pdf_extraction_preserves_page_numbers() -> None:
    pdf_path = PROJECT_ROOT / "data" / "raw_documents" / "central_csss_guidelines.pdf"
    assert pdf_path.exists()
    segments, diag = extract_pdf_pages(pdf_path)
    assert diag["total_pages"] == 4
    assert diag["extracted_pages"] == 4
    assert [s.page_number for s in segments] == [1, 2, 3, 4]
    assert "CENTRAL SECTOR SCHEME" in " ".join(segments[0].text.split()).upper()


def test_chunk_metadata_and_page_preservation() -> None:
    segments = [
        ExtractedSegment(text="Page one content. " * 40, page_number=1, section="Objective"),
        ExtractedSegment(text="Page two content. " * 40, page_number=2, section="Eligibility"),
    ]
    base_meta = {
        "document_id": "doc_test",
        "scheme_id": "test-scheme",
        "scheme_name": "Test Scheme",
        "source_document": "Test PDF",
        "source_type": "PDF",
        "official_source_url": "https://scholarships.gov.in/test.pdf",
        "department": "Ministry of Education",
        "state": "All India",
        "document_date": "2024-02-07",
    }
    chunks = chunk_segments(segments, base_meta, chunk_size=300, chunk_overlap=50)
    assert len(chunks) >= 4
    for ch in chunks:
        assert ch["scheme_id"] == "test-scheme"
        assert ch["official_source_url"] == "https://scholarships.gov.in/test.pdf"
        assert ch["page_number"] in (1, 2)
        assert ch["section"] in ("Objective", "Eligibility")


def test_scanned_pdf_detection_flags_empty_pages(tmp_path: Path) -> None:
    blank_pdf = tmp_path / "scanned_like.pdf"
    doc = pymupdf.open()
    doc.new_page()
    doc.new_page()
    doc.save(blank_pdf)
    doc.close()

    segments, diag = extract_pdf_pages(blank_pdf)
    assert segments == []
    assert diag["total_pages"] == 2
    assert diag["extracted_pages"] == 0
    assert diag["empty_or_scanned_pages"] == [1, 2]

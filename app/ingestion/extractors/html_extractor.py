"""BeautifulSoup-based HTML extractor that preserves section headings without inventing page numbers."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from bs4 import BeautifulSoup

from app.ingestion.cleaner import clean_extracted_text
from app.ingestion.extractors.pdf_extractor import ExtractedSegment

NOISE_TAGS = ["script", "style", "noscript", "nav", "header", "footer", "aside", "iframe"]


def extract_html_sections(html_path: Path, default_section: str = "Official Webpage") -> tuple[list[ExtractedSegment], dict]:
    """Extract cleaned section-level text from a saved official HTML webpage."""
    if not html_path.exists():
        raise FileNotFoundError(f"HTML file not found: {html_path}")

    raw_html = html_path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(raw_html, "lxml")

    for tag in soup(NOISE_TAGS):
        tag.decompose()

    # Prefer main content container if available (common on sje.rajasthan.gov.in and gov portals)
    main_container = (
        soup.find(id="ContentPlaceHolder1")
        or soup.find(id="main")
        or soup.find("main")
        or soup.find("article")
        or soup.body
        or soup
    )

    sections: list[ExtractedSegment] = []
    current_heading: Optional[str] = default_section
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer
        if not buffer:
            return
        combined = clean_extracted_text("\n".join(buffer))
        if len(combined) >= 25:
            sections.append(
                ExtractedSegment(
                    text=combined,
                    page_number=None,
                    section=current_heading or default_section,
                )
            )
        buffer = []

    for elem in main_container.find_all(["h1", "h2", "h3", "h4", "p", "li", "tr", "div"], recursive=True):
        # Skip containers that have nested block elements to avoid duplicating text
        if elem.name == "div" and elem.find(["p", "li", "tr", "h1", "h2", "h3", "h4", "table"]):
            continue
        text = " ".join(elem.get_text(" ", strip=True).split())
        if not text:
            continue
        if elem.name in {"h1", "h2", "h3", "h4"} and len(text) <= 150:
            flush()
            current_heading = text
        else:
            buffer.append(text)

    flush()

    # Fallback if structured traversal produced nothing
    if not sections:
        fallback_text = clean_extracted_text(main_container.get_text("\n", strip=True))
        if fallback_text:
            sections.append(
                ExtractedSegment(
                    text=fallback_text,
                    page_number=None,
                    section=default_section,
                )
            )

    diagnostics = {
        "file": str(html_path),
        "sections_extracted": len(sections),
    }
    return sections, diagnostics

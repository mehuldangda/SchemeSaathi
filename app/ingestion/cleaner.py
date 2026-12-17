"""Text cleaning utilities preserving readable English text, currency symbols, and numbers."""

from __future__ import annotations

import re
import unicodedata


def clean_extracted_text(raw_text: str) -> str:
    """Normalize extracted PDF text while keeping numbers, currency symbols, and formatting intact."""
    if not raw_text:
        return ""

    text = unicodedata.normalize("NFKC", raw_text)
    # Remove null bytes and soft hyphens
    text = text.replace("\x00", "").replace("\u00ad", "")
    # Normalize Windows/Mac line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Collapse horizontal whitespace per line
    lines = [re.sub(r"[ \t\f\v]+", " ", line).strip() for line in text.split("\n")]
    # Collapse 3+ blank lines to a paragraph break
    cleaned_lines: list[str] = []
    blank_run = 0
    for line in lines:
        if not line:
            blank_run += 1
            if blank_run <= 1:
                cleaned_lines.append("")
        else:
            blank_run = 0
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()

"""SQLite schema management for structured scheme metadata and document provenance."""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS schemes (
    scheme_id TEXT PRIMARY KEY,
    scheme_name TEXT NOT NULL,
    scheme_category TEXT NOT NULL,
    government_level TEXT NOT NULL CHECK (government_level IN ('Central', 'State')),
    state TEXT NOT NULL,
    responsible_department TEXT NOT NULL,
    short_purpose TEXT NOT NULL,
    overview TEXT NOT NULL,
    benefits_summary TEXT NOT NULL,
    official_source_url TEXT NOT NULL,
    application_portal_url TEXT,
    verification_status TEXT NOT NULL CHECK (verification_status IN ('verified', 'partially_verified', 'unverified')),
    date_last_verified TEXT NOT NULL,
    academic_year_or_period TEXT,
    deadlines_text TEXT,
    key_conditions_json TEXT NOT NULL,
    eligibility_summary_json TEXT NOT NULL,
    application_steps_json TEXT NOT NULL,
    documents_checklist_json TEXT NOT NULL,
    eligibility_rules_json TEXT NOT NULL,
    limitations_or_notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS source_documents (
    document_id TEXT PRIMARY KEY,
    scheme_id TEXT NOT NULL,
    source_document_name TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN ('PDF', 'HTML', 'FAQ', 'notification')),
    official_source_url TEXT NOT NULL,
    local_file_path TEXT NOT NULL,
    publication_or_revision_date TEXT,
    date_last_verified TEXT NOT NULL,
    academic_year_or_period TEXT,
    verification_status TEXT NOT NULL CHECK (verification_status IN ('verified', 'partially_verified', 'unverified')),
    source_notes TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (scheme_id) REFERENCES schemes (scheme_id) ON DELETE CASCADE
);
"""


def get_connection(db_path: Path) -> sqlite3.Connection:
    """Open a SQLite connection with foreign keys and Row factory enabled."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path) -> None:
    """Create tables if they do not exist."""
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()

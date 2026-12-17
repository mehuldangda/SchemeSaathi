"""Seed SQLite database from verified schemes_manifest.json."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from app.backend.config import get_settings
from app.backend.database.db import get_connection, init_db
from app.backend.schemas.scheme import SchemeDetail

logger = logging.getLogger(__name__)


def seed_database(
    manifest_path: Path | None = None,
    db_path: Path | None = None,
    reset: bool = True,
) -> int:
    """Load verified scheme metadata and eligibility rules into SQLite."""
    settings = get_settings()
    m_path = settings.resolve_path(manifest_path or settings.metadata_manifest_path)
    s_path = settings.resolve_path(db_path or settings.sqlite_db_path)

    if not m_path.exists():
        raise FileNotFoundError(f"Schemes manifest not found: {m_path}")

    init_db(s_path)
    raw = json.loads(m_path.read_text(encoding="utf-8"))
    schemes_raw = raw.get("schemes", [])

    # Validate each scheme record against Pydantic SchemeDetail before inserting
    validated_schemes = [SchemeDetail.model_validate(item) for item in schemes_raw]

    with get_connection(s_path) as conn:
        if reset:
            conn.execute("DELETE FROM source_documents;")
            conn.execute("DELETE FROM schemes;")

        for scheme in validated_schemes:
            conn.execute(
                """
                INSERT OR REPLACE INTO schemes (
                    scheme_id, scheme_name, scheme_category, government_level, state,
                    responsible_department, short_purpose, overview, benefits_summary,
                    official_source_url, application_portal_url, verification_status,
                    date_last_verified, academic_year_or_period, deadlines_text,
                    key_conditions_json, eligibility_summary_json, application_steps_json,
                    documents_checklist_json, eligibility_rules_json, limitations_or_notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    scheme.scheme_id,
                    scheme.scheme_name,
                    scheme.scheme_category,
                    scheme.government_level,
                    scheme.state,
                    scheme.responsible_department,
                    scheme.short_purpose,
                    scheme.overview,
                    scheme.benefits_summary,
                    scheme.official_source_url,
                    scheme.application_portal_url,
                    scheme.verification_status,
                    scheme.date_last_verified,
                    scheme.academic_year_or_period,
                    scheme.deadlines_text,
                    json.dumps(scheme.key_conditions_summary, ensure_ascii=False),
                    json.dumps(scheme.eligibility_summary, ensure_ascii=False),
                    json.dumps(scheme.application_steps, ensure_ascii=False),
                    json.dumps([d.model_dump() for d in scheme.documents_checklist], ensure_ascii=False),
                    json.dumps([r.model_dump() for r in scheme.eligibility_rules], ensure_ascii=False),
                    scheme.limitations_or_notes,
                ),
            )
            for doc in scheme.source_documents:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO source_documents (
                        document_id, scheme_id, source_document_name, source_type,
                        official_source_url, local_file_path, publication_or_revision_date,
                        date_last_verified, academic_year_or_period, verification_status, source_notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        doc.document_id,
                        scheme.scheme_id,
                        doc.source_document_name,
                        doc.source_type,
                        doc.official_source_url,
                        doc.local_file_path,
                        doc.publication_or_revision_date,
                        doc.date_last_verified,
                        doc.academic_year_or_period,
                        doc.verification_status,
                        doc.source_notes,
                    ),
                )
        conn.commit()

    logger.info("Seeded %d schemes into SQLite database at %s", len(validated_schemes), s_path)
    return len(validated_schemes)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    count = seed_database()
    print(f"Seeded {count} schemes into SQLite.")

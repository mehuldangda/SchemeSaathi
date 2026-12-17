"""SQLite-backed service for querying scheme metadata, filters, and details."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from app.backend.config import get_settings
from app.backend.database.db import get_connection
from app.backend.schemas.scheme import (
    DocumentItem,
    SchemeDetail,
    SchemeSourceDocument,
    SchemeSummary,
)


class SchemeService:
    """Reads structured scheme metadata and source provenance from SQLite."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        settings = get_settings()
        self.db_path = settings.resolve_path(db_path or settings.sqlite_db_path)

    def _row_to_summary(self, row: sqlite3.Row) -> SchemeSummary:
        return SchemeSummary(
            scheme_id=row["scheme_id"],
            scheme_name=row["scheme_name"],
            scheme_category=row["scheme_category"],
            government_level=row["government_level"],
            state=row["state"],
            responsible_department=row["responsible_department"],
            short_purpose=row["short_purpose"],
            benefits_summary=row["benefits_summary"],
            official_source_url=row["official_source_url"],
            application_portal_url=row["application_portal_url"],
            verification_status=row["verification_status"],
            date_last_verified=row["date_last_verified"],
            academic_year_or_period=row["academic_year_or_period"],
            deadlines_text=row["deadlines_text"],
            key_conditions_summary=json.loads(row["key_conditions_json"]),
        )

    def _row_to_detail(self, row: sqlite3.Row, docs: list[sqlite3.Row]) -> SchemeDetail:
        return SchemeDetail(
            scheme_id=row["scheme_id"],
            scheme_name=row["scheme_name"],
            scheme_category=row["scheme_category"],
            government_level=row["government_level"],
            state=row["state"],
            responsible_department=row["responsible_department"],
            short_purpose=row["short_purpose"],
            overview=row["overview"],
            benefits_summary=row["benefits_summary"],
            official_source_url=row["official_source_url"],
            application_portal_url=row["application_portal_url"],
            verification_status=row["verification_status"],
            date_last_verified=row["date_last_verified"],
            academic_year_or_period=row["academic_year_or_period"],
            deadlines_text=row["deadlines_text"],
            key_conditions_summary=json.loads(row["key_conditions_json"]),
            eligibility_summary=json.loads(row["eligibility_summary_json"]),
            application_steps=json.loads(row["application_steps_json"]),
            documents_checklist=[DocumentItem.model_validate(d) for d in json.loads(row["documents_checklist_json"])],
            eligibility_rules=json.loads(row["eligibility_rules_json"]),
            source_documents=[SchemeSourceDocument(**dict(d)) for d in docs],
            limitations_or_notes=row["limitations_or_notes"],
        )

    def count_schemes(self) -> int:
        if not self.db_path.exists():
            return 0
        with get_connection(self.db_path) as conn:
            cur = conn.execute("SELECT COUNT(*) FROM schemes;")
            return int(cur.fetchone()[0])

    def list_schemes(
        self,
        government_level: Optional[str] = None,
        state: Optional[str] = None,
        category: Optional[str] = None,
        verification_status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[SchemeSummary]:
        if not self.db_path.exists():
            return []

        clauses: list[str] = []
        params: list[str] = []

        if government_level:
            clauses.append("government_level = ?")
            params.append(government_level)
        if state:
            if state.lower() == "rajasthan":
                clauses.append("(state = 'Rajasthan' OR state = 'All India')")
            else:
                clauses.append("state = ?")
                params.append(state)
        if category:
            clauses.append("scheme_category = ?")
            params.append(category)
        if verification_status:
            clauses.append("verification_status = ?")
            params.append(verification_status)
        if search:
            like = f"%{search.strip()}%"
            clauses.append("(scheme_name LIKE ? OR short_purpose LIKE ? OR responsible_department LIKE ?)")
            params.extend([like, like, like])

        sql = "SELECT * FROM schemes"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY government_level ASC, scheme_name ASC;"

        with get_connection(self.db_path) as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_summary(row) for row in rows]

    def get_scheme_detail(self, scheme_id: str) -> Optional[SchemeDetail]:
        if not self.db_path.exists():
            return None
        with get_connection(self.db_path) as conn:
            row = conn.execute("SELECT * FROM schemes WHERE scheme_id = ?;", (scheme_id,)).fetchone()
            if row is None:
                return None
            docs = conn.execute(
                "SELECT * FROM source_documents WHERE scheme_id = ? ORDER BY document_id;",
                (scheme_id,),
            ).fetchall()
        return self._row_to_detail(row, docs)

    def get_all_scheme_details(
        self,
        scheme_ids: Optional[list[str]] = None,
        government_level: Optional[str] = None,
        state: Optional[str] = None,
        category: Optional[str] = None,
    ) -> list[SchemeDetail]:
        if not self.db_path.exists():
            return []

        clauses: list[str] = []
        params: list[str] = []
        if scheme_ids:
            placeholders = ",".join("?" for _ in scheme_ids)
            clauses.append(f"scheme_id IN ({placeholders})")
            params.extend(scheme_ids)
        if government_level:
            clauses.append("government_level = ?")
            params.append(government_level)
        if state:
            if state.lower() == "rajasthan":
                clauses.append("(state = 'Rajasthan' OR state = 'All India')")
            else:
                clauses.append("state = ?")
                params.append(state)
        if category:
            clauses.append("scheme_category = ?")
            params.append(category)

        sql = "SELECT * FROM schemes"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY government_level ASC, scheme_name ASC;"

        with get_connection(self.db_path) as conn:
            rows = conn.execute(sql, params).fetchall()
            details: list[SchemeDetail] = []
            for row in rows:
                docs = conn.execute(
                    "SELECT * FROM source_documents WHERE scheme_id = ? ORDER BY document_id;",
                    (row["scheme_id"],),
                ).fetchall()
                details.append(self._row_to_detail(row, docs))
        return details

"""Tests for SQLite seeding, manifest verification, and SchemeService queries."""

from __future__ import annotations

import json
from pathlib import Path

from app.backend.config import PROJECT_ROOT
from app.backend.database.seed import seed_database
from app.backend.schemas.scheme import SchemeDetail
from app.backend.services.scheme_service import SchemeService


def test_manifest_validates_all_active_schemes_and_excludes_unverified() -> None:
    manifest_path = PROJECT_ROOT / "data" / "metadata" / "schemes_manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    schemes = [SchemeDetail.model_validate(s) for s in data["schemes"]]
    assert len(schemes) == 19
    assert all(s.verification_status == "verified" for s in schemes)

    central = [s for s in schemes if s.government_level == "Central"]
    state = [s for s in schemes if s.government_level == "State"]
    assert len(central) == 16
    assert len(state) == 3

    excluded_path = PROJECT_ROOT / "data" / "metadata" / "excluded_schemes_audit.json"
    excluded = json.loads(excluded_path.read_text(encoding="utf-8"))
    assert len(excluded["excluded_schemes"]) == 3


def test_sqlite_seed_and_filters(tmp_path: Path) -> None:
    db_path = tmp_path / "test_schemes.db"
    count = seed_database(db_path=db_path, reset=True)
    assert count == 19

    service = SchemeService(db_path=db_path)
    assert service.count_schemes() == 19

    raj_and_all = service.list_schemes(state="Rajasthan")
    assert len(raj_and_all) == 19

    state_only = service.list_schemes(government_level="State")
    assert all(s.government_level == "State" for s in state_only)
    assert len(state_only) == 3

    csss = service.get_scheme_detail("central-pm-usp-csss")
    assert csss is not None
    assert len(csss.documents_checklist) >= 3
    assert len(csss.source_documents) >= 1

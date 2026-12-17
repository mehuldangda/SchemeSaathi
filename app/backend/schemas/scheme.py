"""Pydantic schemas for schemes, documents, checklists, and eligibility rules."""

from __future__ import annotations

from typing import Any, Literal, Optional, Union

from pydantic import BaseModel, Field

RuleOperator = Literal[
    "equals",
    "not_equals",
    "in",
    "not_in",
    "greater_than",
    "greater_than_or_equal",
    "less_than",
    "less_than_or_equal",
    "between",
]


class LeafRule(BaseModel):
    """A single deterministic field check against a user profile."""

    type: Literal["rule"] = "rule"
    field: str
    operator: RuleOperator
    value: Any
    mandatory: bool = True
    label: str
    description: str
    source_reference: str
    verified: bool = True


class RuleGroup(BaseModel):
    """Composite rule combining child rules with ALL (AND) or ANY (OR) logic."""

    type: Literal["group"] = "group"
    logic: Literal["ALL", "ANY"]
    conditions: list[Union["LeafRule", "RuleGroup"]] = Field(default_factory=list)
    mandatory: bool = True
    label: str
    description: str = ""
    source_reference: str = ""
    verified: bool = True


RuleGroup.model_rebuild()
EligibilityRuleNode = Union[LeafRule, RuleGroup]


class DocumentItem(BaseModel):
    """An application document item with verification status."""

    name: str
    requirement_type: Literal["officially_required", "conditional", "unconfirmed"]
    notes: str = ""
    source_reference: str = ""


class SchemeSourceDocument(BaseModel):
    """Provenance record for an official document associated with a scheme."""

    document_id: str
    scheme_id: str
    source_document_name: str
    source_type: Literal["PDF", "HTML", "FAQ", "notification"]
    official_source_url: str
    local_file_path: str
    publication_or_revision_date: Optional[str] = None
    date_last_verified: str
    academic_year_or_period: Optional[str] = None
    verification_status: Literal["verified", "partially_verified", "unverified"] = "verified"
    source_notes: str = ""


class SchemeSummary(BaseModel):
    """Compact scheme metadata for discovery and listing."""

    scheme_id: str
    scheme_name: str
    scheme_category: str
    government_level: Literal["Central", "State"]
    state: str
    responsible_department: str
    short_purpose: str
    benefits_summary: str
    official_source_url: str
    application_portal_url: Optional[str] = None
    verification_status: Literal["verified", "partially_verified", "unverified"]
    date_last_verified: str
    academic_year_or_period: Optional[str] = None
    deadlines_text: Optional[str] = None
    key_conditions_summary: list[str] = Field(default_factory=list)


class SchemeDetail(SchemeSummary):
    """Full scheme metadata including rules, documents, and application steps."""

    overview: str
    eligibility_summary: list[str] = Field(default_factory=list)
    application_steps: list[str] = Field(default_factory=list)
    documents_checklist: list[DocumentItem] = Field(default_factory=list)
    eligibility_rules: list[EligibilityRuleNode] = Field(default_factory=list)
    source_documents: list[SchemeSourceDocument] = Field(default_factory=list)
    limitations_or_notes: str = ""


class SchemeComparisonRequest(BaseModel):
    """Request to compare two or more schemes side by side."""

    scheme_ids: list[str] = Field(..., min_length=2, max_length=4)


class SchemeComparisonResponse(BaseModel):
    """Structured side-by-side comparison payload."""

    schemes: list[SchemeDetail]
    disclaimer: str = (
        "Comparison is based solely on verified official scheme metadata and documents. "
        "Confirm final details with the responsible government department."
    )

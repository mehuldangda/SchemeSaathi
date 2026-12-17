"""Pydantic schemas for user profile and deterministic eligibility evaluation."""

from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

PREFER_NOT_TO_SAY = "Prefer not to say"

EligibilityOutcome = Literal[
    "Eligible based on available criteria",
    "Potentially eligible / More information needed",
    "Not eligible based on stated criteria",
    "Unable to determine",
]

ConditionStatus = Literal["PASS", "FAIL", "UNKNOWN"]


class UserProfile(BaseModel):
    """Non-PII citizen/student profile used for rule-based eligibility evaluation."""

    age: Optional[int] = Field(default=None, ge=0, le=120)
    state: Optional[str] = None
    district: Optional[str] = None
    gender: Optional[str] = None
    social_category: Optional[str] = None
    annual_family_income: Optional[int] = Field(default=None, ge=0, le=100_000_000)
    is_student: Optional[bool] = None
    residence_type: Optional[str] = None
    is_minority: Optional[bool] = None
    education_level: Optional[str] = None
    education_status: Optional[str] = None
    occupation: Optional[str] = None
    has_disability: Optional[bool] = None
    disability_percentage: Optional[int] = Field(default=None, ge=0, le=100)
    is_orphan_or_single_parent_child: Optional[bool] = None
    is_ward_of_beedi_cine_mine_worker: Optional[bool] = None
    previous_exam_percentage: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    living_away_from_home_rented: Optional[bool] = None

    @field_validator(
        "state",
        "district",
        "gender",
        "social_category",
        "residence_type",
        "education_level",
        "education_status",
        "occupation",
        mode="before",
    )
    @classmethod
    def normalize_optional_strings(cls, value: Any) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, str):
            cleaned = value.strip()
            if not cleaned or cleaned.lower() in {PREFER_NOT_TO_SAY.lower(), "not specified"}:
                return None
            return cleaned
        return str(value)

    @model_validator(mode="after")
    def sync_student_status(self) -> "UserProfile":
        if self.education_status is None and self.is_student is not None:
            self.education_status = "Enrolled / Studying" if self.is_student else "Not Enrolled"
        return self


class ConditionResult(BaseModel):
    """Evaluation result for a single eligibility condition."""

    condition_label: str
    field: Optional[str] = None
    status: ConditionStatus
    mandatory: bool = True
    user_value: Any = None
    required_condition: str
    explanation: str
    source_reference: str
    verified: bool = True


class SchemeEligibilityResult(BaseModel):
    """Complete deterministic eligibility outcome for one scheme."""

    scheme_id: str
    scheme_name: str
    government_level: Literal["Central", "State"]
    state: str
    scheme_category: str
    responsible_department: str
    short_purpose: str
    official_source_url: str
    verification_status: Literal["verified", "partially_verified", "unverified"]
    outcome: EligibilityOutcome
    conditions: list[ConditionResult] = Field(default_factory=list)
    passed_count: int = 0
    failed_count: int = 0
    unknown_count: int = 0
    summary_reason: str
    disclaimer: str = (
        "Preliminary rule-based assessment based on available official criteria. "
        "This is not an official approval or guarantee of benefits."
    )


class EligibilityEvaluateRequest(BaseModel):
    """Request payload for evaluating a user profile across schemes."""

    profile: UserProfile
    scheme_ids: Optional[list[str]] = None
    government_level: Optional[Literal["Central", "State"]] = None
    state_filter: Optional[str] = None
    category_filter: Optional[str] = None


class EligibilityEvaluateResponse(BaseModel):
    """Response payload with deterministic assessments across matching schemes."""

    total_evaluated: int
    results: list[SchemeEligibilityResult]
    disclaimer: str = (
        "SchemeSaathi is an independent educational project. Eligibility results are "
        "preliminary and informational only; verify with the responsible government department."
    )


DiscoveryBucket = Literal[
    "Matches Your Profile",
    "May Apply — More Details Needed",
    "Not Eligible / Does Not Match",
    "Unable to Assess",
]


class FollowUpFieldSpec(BaseModel):
    """Metadata describing a single unresolved scheme-specific profile question."""

    field: str
    label: str
    input_type: Literal["select", "number_int", "number_float", "boolean"]
    options: list[str] = Field(default_factory=list)
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    placeholder: str = ""
    help_text: str = ""


class DiscoverySchemeResult(BaseModel):
    """Discovery-stage classification for one scheme paired with exact missing fields."""

    scheme_id: str
    scheme_name: str
    government_level: Literal["Central", "State"]
    state: str
    scheme_category: str
    responsible_department: str
    short_purpose: str
    benefits_summary: str
    official_source_url: str
    verification_status: Literal["verified", "partially_verified", "unverified"]
    discovery_bucket: DiscoveryBucket
    summary_reason: str
    missing_fields: list[str] = Field(default_factory=list)
    missing_field_specs: list[FollowUpFieldSpec] = Field(default_factory=list)
    eligibility_result: SchemeEligibilityResult
    limitations_or_notes: str = ""


class DiscoveryRequest(BaseModel):
    """Request payload for minimal-profile discovery."""

    profile: UserProfile
    central_only: bool = False


class DiscoveryResponse(BaseModel):
    """Categorized discovery response without arbitrary scores or ML black-box ranking."""

    total_schemes: int
    matches_count: int
    may_apply_count: int
    not_eligible_count: int
    unable_count: int
    matches: list[DiscoverySchemeResult] = Field(default_factory=list)
    may_apply: list[DiscoverySchemeResult] = Field(default_factory=list)
    not_eligible: list[DiscoverySchemeResult] = Field(default_factory=list)
    unable_to_assess: list[DiscoverySchemeResult] = Field(default_factory=list)
    disclaimer: str = (
        "Preliminary discovery based solely on available structured rules. Confirm final eligibility "
        "and institutional/portal requirements with the responsible government department."
    )


class SchemeCheckRequest(BaseModel):
    """Request payload for checking/re-evaluating a single selected scheme."""

    profile: UserProfile


class SchemeCheckResponse(BaseModel):
    """Detailed scheme-specific verification result plus only unresolved follow-up fields."""

    scheme_id: str
    scheme_name: str
    discovery_bucket: DiscoveryBucket
    eligibility_result: SchemeEligibilityResult
    missing_fields: list[str] = Field(default_factory=list)
    missing_field_specs: list[FollowUpFieldSpec] = Field(default_factory=list)
    limitations_or_notes: str = ""
    disclaimer: str = (
        "This is a preliminary rule-based check, not an official approval or guarantee of benefits."
    )

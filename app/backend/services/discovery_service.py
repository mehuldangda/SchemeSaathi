"""Deterministic Discovery-First and scheme-specific follow-up resolution service."""

from __future__ import annotations

from typing import Any

from app.backend.schemas.profile import (
    DiscoveryBucket,
    DiscoveryResponse,
    DiscoverySchemeResult,
    SchemeCheckResponse,
    UserProfile,
)
from app.backend.schemas.scheme import EligibilityRuleNode, LeafRule, RuleGroup, SchemeDetail
from app.backend.services.eligibility_engine import _evaluate_node, evaluate_scheme
from app.backend.services.field_registry import get_field_specs


def collect_unresolved_fields(
    rules: list[EligibilityRuleNode],
    profile_dict: dict[str, Any],
) -> tuple[list[str], bool]:
    """Walk rule trees with three-valued ALL/ANY logic to find only unresolved fields.

    Returns:
        (missing_fields, has_unverified_unknown)
        - Already-resolved branches (`PASS` or `FAIL`) are skipped so resolved ANY
          groups do not ask irrelevant follow-up questions.
        - Unverified official rules (`verified=False`) are flagged separately and do
          not prompt the user for personal inputs.
    """
    missing: list[str] = []
    has_unverified_unknown = False

    def walk(node: EligibilityRuleNode) -> None:
        nonlocal has_unverified_unknown
        node_result = _evaluate_node(node, profile_dict)

        # Resolved PASS or FAIL nodes never require user follow-ups.
        if node_result.status in ("PASS", "FAIL"):
            return

        if not node.verified:
            has_unverified_unknown = True
            return

        if isinstance(node, LeafRule):
            if profile_dict.get(node.field) is None and node.field not in missing:
                missing.append(node.field)
            return

        assert isinstance(node, RuleGroup)
        for child in node.conditions:
            child_res = _evaluate_node(child, profile_dict)
            if child_res.status == "UNKNOWN":
                walk(child)

    for rule in rules:
        walk(rule)

    return missing, has_unverified_unknown


def classify_scheme_discovery(
    scheme: SchemeDetail,
    profile: UserProfile,
) -> DiscoverySchemeResult:
    """Classify one verified/incomplete scheme deterministically for discovery."""
    profile_dict = profile.model_dump()
    eligibility = evaluate_scheme(scheme, profile)
    missing_fields, has_unverified_unknown = collect_unresolved_fields(
        scheme.eligibility_rules, profile_dict
    )
    missing_specs = get_field_specs(missing_fields)

    bucket: DiscoveryBucket
    if scheme.verification_status == "unverified" or not scheme.eligibility_rules:
        bucket = "Unable to Assess"
        missing_fields = []
        missing_specs = []
        reason = (
            "Official structured eligibility criteria are incomplete or unverified. "
            "Refer directly to the official department portal."
        )
    elif eligibility.outcome == "Not eligible based on stated criteria":
        bucket = "Not Eligible / Does Not Match"
        missing_fields = []
        missing_specs = []
        reason = eligibility.summary_reason
    elif eligibility.outcome == "Eligible based on available criteria":
        bucket = "Matches Your Profile"
        missing_fields = []
        missing_specs = []
        reason = eligibility.summary_reason
    elif not missing_fields and (
        eligibility.outcome == "Unable to determine" or has_unverified_unknown
    ):
        bucket = "Unable to Assess"
        reason = (
            "Remaining unresolved conditions depend on unverified official guideline details "
            "rather than missing profile inputs."
        )
    else:
        bucket = "May Apply — More Details Needed"
        needed_labels = ", ".join(spec.label.rstrip("?") for spec in missing_specs) or ", ".join(missing_fields)
        if missing_fields:
            reason = f"No rules failed so far. Needs scheme-specific details: {', '.join(missing_fields)}."
        else:
            reason = eligibility.summary_reason

    return DiscoverySchemeResult(
        scheme_id=scheme.scheme_id,
        scheme_name=scheme.scheme_name,
        government_level=scheme.government_level,
        state=scheme.state,
        scheme_category=scheme.scheme_category,
        responsible_department=scheme.responsible_department,
        short_purpose=scheme.short_purpose,
        benefits_summary=scheme.benefits_summary,
        official_source_url=scheme.official_source_url,
        verification_status=scheme.verification_status,
        discovery_bucket=bucket,
        summary_reason=reason,
        missing_fields=missing_fields,
        missing_field_specs=missing_specs,
        eligibility_result=eligibility,
        limitations_or_notes=scheme.limitations_or_notes,
    )


def discover_schemes(
    schemes: list[SchemeDetail],
    profile: UserProfile,
    central_only: bool = False,
) -> DiscoveryResponse:
    """Group all applicable schemes into deterministic discovery categories."""
    target_schemes = (
        [s for s in schemes if s.government_level == "Central"]
        if central_only
        else list(schemes)
    )

    matches: list[DiscoverySchemeResult] = []
    may_apply: list[DiscoverySchemeResult] = []
    not_eligible: list[DiscoverySchemeResult] = []
    unable: list[DiscoverySchemeResult] = []

    for scheme in sorted(target_schemes, key=lambda s: (s.government_level, s.scheme_name)):
        classified = classify_scheme_discovery(scheme, profile)
        if classified.discovery_bucket == "Matches Your Profile":
            matches.append(classified)
        elif classified.discovery_bucket == "May Apply — More Details Needed":
            may_apply.append(classified)
        elif classified.discovery_bucket == "Not Eligible / Does Not Match":
            not_eligible.append(classified)
        else:
            unable.append(classified)

    # Order May Apply deterministically by fewest remaining missing fields first, then name.
    may_apply.sort(key=lambda item: (len(item.missing_fields), item.government_level, item.scheme_name))

    return DiscoveryResponse(
        total_schemes=len(target_schemes),
        matches_count=len(matches),
        may_apply_count=len(may_apply),
        not_eligible_count=len(not_eligible),
        unable_count=len(unable),
        matches=matches,
        may_apply=may_apply,
        not_eligible=not_eligible,
        unable_to_assess=unable,
    )


def check_single_scheme(scheme: SchemeDetail, profile: UserProfile) -> SchemeCheckResponse:
    """Evaluate a single selected scheme and return only unresolved follow-up questions."""
    classified = classify_scheme_discovery(scheme, profile)
    return SchemeCheckResponse(
        scheme_id=scheme.scheme_id,
        scheme_name=scheme.scheme_name,
        discovery_bucket=classified.discovery_bucket,
        eligibility_result=classified.eligibility_result,
        missing_fields=classified.missing_fields,
        missing_field_specs=classified.missing_field_specs,
        limitations_or_notes=scheme.limitations_or_notes,
    )

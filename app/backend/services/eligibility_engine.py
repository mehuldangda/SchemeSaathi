"""Deterministic, rule-based eligibility evaluation engine.

This module intentionally has zero LLM dependencies. Every condition is evaluated
using explicit, type-safe comparison operators over structured rules.
"""

from __future__ import annotations

from typing import Any

from app.backend.schemas.profile import (
    ConditionResult,
    ConditionStatus,
    EligibilityOutcome,
    SchemeEligibilityResult,
    UserProfile,
)
from app.backend.schemas.scheme import EligibilityRuleNode, LeafRule, RuleGroup, SchemeDetail


def _format_required_condition(operator: str, value: Any) -> str:
    """Format a human-readable description of a rule requirement."""
    if operator == "equals":
        return f"Must be {value}"
    if operator == "not_equals":
        return f"Must not be {value}"
    if operator == "in":
        if isinstance(value, (list, tuple, set)):
            return "Must be one of: " + ", ".join(str(v) for v in value)
        return f"Must be in {value}"
    if operator == "not_in":
        if isinstance(value, (list, tuple, set)):
            return "Must not be: " + ", ".join(str(v) for v in value)
        return f"Must not be in {value}"
    if operator == "less_than_or_equal":
        return f"<= {value:,}" if isinstance(value, (int, float)) else f"<= {value}"
    if operator == "less_than":
        return f"< {value:,}" if isinstance(value, (int, float)) else f"< {value}"
    if operator == "greater_than_or_equal":
        return f">= {value:,}" if isinstance(value, (int, float)) else f">= {value}"
    if operator == "greater_than":
        return f"> {value:,}" if isinstance(value, (int, float)) else f"> {value}"
    if operator == "between" and isinstance(value, (list, tuple)) and len(value) == 2:
        return f"Between {value[0]} and {value[1]} (inclusive)"
    return f"{operator} {value}"


def _compare_values(user_value: Any, operator: str, target: Any) -> bool:
    """Evaluate a single deterministic operator without eval()."""
    if isinstance(user_value, str):
        norm_user = user_value.strip().lower()
    else:
        norm_user = user_value

    if operator == "equals":
        if isinstance(target, str) and isinstance(norm_user, str):
            return norm_user == target.strip().lower()
        return user_value == target

    if operator == "not_equals":
        if isinstance(target, str) and isinstance(norm_user, str):
            return norm_user != target.strip().lower()
        return user_value != target

    if operator == "in":
        targets = [t.strip().lower() if isinstance(t, str) else t for t in target]
        return norm_user in targets

    if operator == "not_in":
        targets = [t.strip().lower() if isinstance(t, str) else t for t in target]
        return norm_user not in targets

    if operator == "greater_than":
        return float(user_value) > float(target)

    if operator == "greater_than_or_equal":
        return float(user_value) >= float(target)

    if operator == "less_than":
        return float(user_value) < float(target)

    if operator == "less_than_or_equal":
        return float(user_value) <= float(target)

    if operator == "between":
        if not isinstance(target, (list, tuple)) or len(target) != 2:
            raise ValueError(f"Invalid 'between' bounds: {target}")
        low, high = float(target[0]), float(target[1])
        val = float(user_value)
        return low <= val <= high

    raise ValueError(f"Unsupported operator: {operator}")


def _evaluate_leaf(rule: LeafRule, profile_dict: dict[str, Any]) -> ConditionResult:
    """Evaluate a single LeafRule against the user's profile."""
    user_val = profile_dict.get(rule.field)
    required_text = _format_required_condition(rule.operator, rule.value)

    if not rule.verified:
        return ConditionResult(
            condition_label=rule.label,
            field=rule.field,
            status="UNKNOWN",
            mandatory=rule.mandatory,
            user_value=user_val,
            required_condition=required_text,
            explanation=(
                f"Official criteria for '{rule.label}' could not be fully verified from the available "
                "official source. Please confirm with the responsible department."
            ),
            source_reference=rule.source_reference,
            verified=False,
        )

    if user_val is None:
        return ConditionResult(
            condition_label=rule.label,
            field=rule.field,
            status="UNKNOWN",
            mandatory=rule.mandatory,
            user_value=None,
            required_condition=required_text,
            explanation=f"Profile information for '{rule.field}' was not provided, so this condition cannot be confirmed.",
            source_reference=rule.source_reference,
            verified=True,
        )

    try:
        passed = _compare_values(user_val, rule.operator, rule.value)
    except (TypeError, ValueError):
        return ConditionResult(
            condition_label=rule.label,
            field=rule.field,
            status="UNKNOWN",
            mandatory=rule.mandatory,
            user_value=user_val,
            required_condition=required_text,
            explanation=f"Could not compare provided value '{user_val}' against '{required_text}'.",
            source_reference=rule.source_reference,
            verified=rule.verified,
        )

    status: ConditionStatus = "PASS" if passed else "FAIL"
    explanation = (
        f"{rule.description} Provided value ({user_val}) satisfies {required_text}."
        if passed
        else f"{rule.description} Provided value ({user_val}) does not satisfy {required_text}."
    )
    return ConditionResult(
        condition_label=rule.label,
        field=rule.field,
        status=status,
        mandatory=rule.mandatory,
        user_value=user_val,
        required_condition=required_text,
        explanation=explanation,
        source_reference=rule.source_reference,
        verified=True,
    )


def _evaluate_node(node: EligibilityRuleNode, profile_dict: dict[str, Any]) -> ConditionResult:
    """Recursively evaluate a LeafRule or RuleGroup (ALL / ANY)."""
    if isinstance(node, LeafRule):
        return _evaluate_leaf(node, profile_dict)

    assert isinstance(node, RuleGroup)
    if not node.verified:
        return ConditionResult(
            condition_label=node.label,
            field=None,
            status="UNKNOWN",
            mandatory=node.mandatory,
            user_value=None,
            required_condition=f"{node.logic} of {len(node.conditions)} criteria",
            explanation=(
                f"Composite rule '{node.label}' is marked unverified and cannot be confirmed automatically."
            ),
            source_reference=node.source_reference,
            verified=False,
        )

    if not node.conditions:
        return ConditionResult(
            condition_label=node.label,
            field=None,
            status="UNKNOWN",
            mandatory=node.mandatory,
            user_value=None,
            required_condition="Official conditions unavailable",
            explanation="No structured sub-conditions are defined for this group.",
            source_reference=node.source_reference,
            verified=False,
        )

    child_results = [_evaluate_node(child, profile_dict) for child in node.conditions]
    statuses = [c.status for c in child_results]

    if node.logic == "ALL":
        if "FAIL" in statuses:
            group_status: ConditionStatus = "FAIL"
        elif "UNKNOWN" in statuses:
            group_status = "UNKNOWN"
        else:
            group_status = "PASS"
        req_text = "ALL of: " + "; ".join(f"{c.condition_label} ({c.required_condition})" for c in child_results)
    else:  # ANY
        if "PASS" in statuses:
            group_status = "PASS"
        elif "UNKNOWN" in statuses:
            group_status = "UNKNOWN"
        else:
            group_status = "FAIL"
        req_text = "ANY of: " + "; ".join(f"{c.condition_label} ({c.required_condition})" for c in child_results)

    sub_summary = "; ".join(f"{c.condition_label}: {c.status}" for c in child_results)
    user_vals = {c.field: c.user_value for c in child_results if c.field is not None}

    return ConditionResult(
        condition_label=node.label,
        field=None,
        status=group_status,
        mandatory=node.mandatory,
        user_value=user_vals if user_vals else None,
        required_condition=req_text,
        explanation=f"{node.description or node.label} Sub-checks -> [{sub_summary}].",
        source_reference=node.source_reference or child_results[0].source_reference,
        verified=all(c.verified for c in child_results),
    )


def evaluate_scheme(scheme: SchemeDetail, profile: UserProfile) -> SchemeEligibilityResult:
    """Evaluate a user profile deterministically against a single scheme's rules."""
    profile_dict = profile.model_dump()

    if scheme.verification_status == "unverified" or not scheme.eligibility_rules:
        return SchemeEligibilityResult(
            scheme_id=scheme.scheme_id,
            scheme_name=scheme.scheme_name,
            government_level=scheme.government_level,
            state=scheme.state,
            scheme_category=scheme.scheme_category,
            responsible_department=scheme.responsible_department,
            short_purpose=scheme.short_purpose,
            official_source_url=scheme.official_source_url,
            verification_status=scheme.verification_status,
            outcome="Unable to determine",
            conditions=[],
            passed_count=0,
            failed_count=0,
            unknown_count=0,
            summary_reason=(
                "Official structured eligibility criteria for this scheme are incomplete or unverified. "
                "Please refer to the official department portal."
            ),
        )

    condition_results = [_evaluate_node(rule, profile_dict) for rule in scheme.eligibility_rules]
    passed_count = sum(1 for c in condition_results if c.status == "PASS")
    failed_count = sum(1 for c in condition_results if c.status == "FAIL")
    unknown_count = sum(1 for c in condition_results if c.status == "UNKNOWN")

    mandatory_results = [c for c in condition_results if c.mandatory]
    mandatory_fails = [c for c in mandatory_results if c.status == "FAIL"]
    mandatory_unknowns = [c for c in mandatory_results if c.status == "UNKNOWN"]
    mandatory_passes = [c for c in mandatory_results if c.status == "PASS"]

    outcome: EligibilityOutcome
    if mandatory_fails:
        outcome = "Not eligible based on stated criteria"
        failed_names = ", ".join(c.condition_label for c in mandatory_fails)
        summary_reason = f"Does not meet mandatory criteria: {failed_names}."
    elif mandatory_results and all(not c.verified for c in mandatory_results):
        outcome = "Unable to determine"
        summary_reason = "Mandatory eligibility criteria could not be verified against official guidelines."
    elif not mandatory_unknowns and scheme.verification_status == "verified":
        outcome = "Eligible based on available criteria"
        summary_reason = (
            f"All {len(mandatory_passes)} mandatory criteria pass based on the profile provided. "
            "Confirm additional scheme-specific conditions on the official portal."
        )
    elif mandatory_passes or (unknown_count < len(condition_results)):
        outcome = "Potentially eligible / More information needed"
        missing_names = ", ".join(c.condition_label for c in mandatory_unknowns)
        if scheme.verification_status == "partially_verified" and not mandatory_unknowns:
            summary_reason = (
                "Known criteria pass, but some official scheme rules are only partially verified."
            )
        else:
            summary_reason = f"Matching so far, but more information/verification needed for: {missing_names}."
    else:
        outcome = "Unable to determine"
        summary_reason = (
            "Insufficient profile information provided to evaluate the mandatory scheme criteria."
        )

    return SchemeEligibilityResult(
        scheme_id=scheme.scheme_id,
        scheme_name=scheme.scheme_name,
        government_level=scheme.government_level,
        state=scheme.state,
        scheme_category=scheme.scheme_category,
        responsible_department=scheme.responsible_department,
        short_purpose=scheme.short_purpose,
        official_source_url=scheme.official_source_url,
        verification_status=scheme.verification_status,
        outcome=outcome,
        conditions=condition_results,
        passed_count=passed_count,
        failed_count=failed_count,
        unknown_count=unknown_count,
        summary_reason=summary_reason,
    )


def evaluate_all_schemes(
    schemes: list[SchemeDetail],
    profile: UserProfile,
) -> list[SchemeEligibilityResult]:
    """Evaluate all provided schemes and group clearly by eligibility outcome (no arbitrary scores)."""
    outcome_order = {
        "Eligible based on available criteria": 0,
        "Potentially eligible / More information needed": 1,
        "Unable to determine": 2,
        "Not eligible based on stated criteria": 3,
    }
    results = [evaluate_scheme(scheme, profile) for scheme in schemes]
    results.sort(key=lambda r: (outcome_order[r.outcome], r.government_level, r.scheme_name))
    return results

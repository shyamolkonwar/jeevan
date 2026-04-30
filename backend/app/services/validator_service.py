from app.schemas.triage import (
    RedFlag,
    ReferralRecommendation,
    ReferralUrgency,
    TriagePriority,
    TriageRequest,
    TriageResponse,
    UncertaintyLevel,
)
from app.services.audit_service import create_audit_id
from app.services.rules_service import infer_data_gaps

PRIORITY_ORDER = {
    TriagePriority.non_urgent: 1,
    TriagePriority.urgent: 2,
    TriagePriority.emergency: 3,
}

SAFE_ACTION_PREFIXES = (
    "refer",
    "arrange",
    "monitor",
    "repeat",
    "reassess",
    "escalate",
    "manage",
    "observe",
    "check",
)


def _coerce_priority(value: str | None, default: TriagePriority) -> TriagePriority:
    if value in {item.value for item in TriagePriority}:
        return TriagePriority(value)
    return default


def _coerce_uncertainty(value: str | None, fallback_high: bool) -> UncertaintyLevel:
    if value in {item.value for item in UncertaintyLevel}:
        return UncertaintyLevel(value)
    return UncertaintyLevel.high if fallback_high else UncertaintyLevel.medium


def _sanitize_actions(actions: list[str], priority: TriagePriority) -> list[str]:
    cleaned: list[str] = []
    for action in actions:
        text = action.strip()
        if not text:
            continue
        if text.lower().startswith(SAFE_ACTION_PREFIXES):
            cleaned.append(text)

    if cleaned:
        return cleaned[:5]

    if priority == TriagePriority.emergency:
        return ["Refer immediately to the nearest higher-level facility."]
    if priority == TriagePriority.urgent:
        return ["Arrange same-day clinician review or referral."]
    return ["Manage locally if stable and reassess if symptoms worsen."]


def _merge_red_flags(model_flags: list[dict], rule_flags: list[RedFlag]) -> list[RedFlag]:
    merged = {(item.label, item.reason): item for item in rule_flags}
    for item in model_flags:
        label = str(item.get("label", "")).strip()
        severity = str(item.get("severity", "medium")).strip() or "medium"
        reason = str(item.get("reason", "")).strip()
        if not label or not reason:
            continue
        merged[(label, reason)] = RedFlag(label=label, severity=severity, reason=reason)
    return list(merged.values())


def _default_referral(priority: TriagePriority) -> ReferralRecommendation:
    if priority == TriagePriority.emergency:
        return ReferralRecommendation(
            needed=True,
            urgency=ReferralUrgency.immediate,
            facility_type="hospital_or_emergency_center",
        )
    if priority == TriagePriority.urgent:
        return ReferralRecommendation(
            needed=True,
            urgency=ReferralUrgency.same_day,
            facility_type="doctor_led_clinic_or_hospital",
        )
    return ReferralRecommendation(
        needed=False,
        urgency=ReferralUrgency.local_monitoring,
        facility_type="local_clinic",
    )


def validate_model_output(
    request: TriageRequest,
    model_output: dict,
    model_source: str,
    rule_priority: TriagePriority | None,
    rule_flags: list[RedFlag],
    rule_notes: list[str],
) -> TriageResponse:
    inferred_gaps = infer_data_gaps(request)
    model_priority = _coerce_priority(model_output.get("triage_priority"), TriagePriority.non_urgent)
    final_priority = model_priority
    if rule_priority and PRIORITY_ORDER[rule_priority] > PRIORITY_ORDER[model_priority]:
        final_priority = rule_priority

    uncertainty = _coerce_uncertainty(model_output.get("uncertainty_level"), bool(inferred_gaps))
    if inferred_gaps and uncertainty == UncertaintyLevel.low:
        uncertainty = UncertaintyLevel.medium

    model_flags = model_output.get("red_flags", [])
    merged_flags = _merge_red_flags(model_flags if isinstance(model_flags, list) else [], rule_flags)

    recommended_actions = _sanitize_actions(
        model_output.get("recommended_actions", []) if isinstance(model_output.get("recommended_actions"), list) else [],
        final_priority,
    )

    raw_referral = model_output.get("referral_recommendation")
    if isinstance(raw_referral, dict):
        try:
            referral = ReferralRecommendation(**raw_referral)
        except Exception:
            referral = _default_referral(final_priority)
    else:
        referral = _default_referral(final_priority)

    reasoning_summary = str(model_output.get("reasoning_summary", "")).strip()
    if not reasoning_summary:
        reasoning_summary = " ".join(rule_notes) if rule_notes else "Assessment generated from structured symptom and vital review."

    data_gaps = model_output.get("data_gaps", []) if isinstance(model_output.get("data_gaps"), list) else []
    merged_gaps = list(dict.fromkeys([*(str(item) for item in data_gaps), *inferred_gaps]))

    urgency_score = model_output.get("urgency_score")
    if not isinstance(urgency_score, int) or urgency_score < 1 or urgency_score > 5:
        urgency_score = {TriagePriority.non_urgent: 2, TriagePriority.urgent: 4, TriagePriority.emergency: 5}[final_priority]
    elif final_priority == TriagePriority.emergency and urgency_score < 5:
        urgency_score = 5
    elif final_priority == TriagePriority.urgent and urgency_score < 4:
        urgency_score = 4

    return TriageResponse(
        triage_priority=final_priority,
        urgency_score=urgency_score,
        red_flags=merged_flags,
        recommended_actions=recommended_actions,
        referral_recommendation=referral,
        reasoning_summary=reasoning_summary,
        uncertainty_level=uncertainty,
        data_gaps=merged_gaps,
        audit_id=create_audit_id(),
        model_source=model_source,
        raw_model_output=model_output,
    )

from app.schemas.triage import (
    ReferralRecommendation,
    ReferralUrgency,
    TriagePriority,
    TriageRequest,
    TriageResponse,
    UncertaintyLevel,
)
from app.services.audit_service import create_audit_id, save_assessment
from app.services.gemma_service import gemma_service
from app.services.prompt_service import build_triage_prompt
from app.services.rules_service import evaluate_rules, infer_data_gaps
from app.services.validator_service import validate_model_output


def _priority_score(priority: TriagePriority) -> int:
    return {
        TriagePriority.non_urgent: 2,
        TriagePriority.urgent: 4,
        TriagePriority.emergency: 5,
    }[priority]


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


def _fallback_response(request: TriageRequest) -> TriageResponse:
    rule_priority, rule_flags, rule_notes = evaluate_rules(request)
    data_gaps = infer_data_gaps(request)
    final_priority = rule_priority or TriagePriority.non_urgent

    actions = [
        "Record repeat vitals if the patient status changes.",
        "Escalate immediately if new danger signs appear.",
    ]
    if final_priority == TriagePriority.emergency:
        actions.insert(0, "Refer immediately to the nearest higher-level facility.")
    elif final_priority == TriagePriority.urgent:
        actions.insert(0, "Arrange clinician review as soon as possible today.")
    else:
        actions.insert(0, "Manage locally if stable and continue observation.")

    uncertainty = UncertaintyLevel.high if data_gaps else UncertaintyLevel.medium
    reasoning_bits = rule_notes or ["No deterministic red flag rule was triggered."]

    return TriageResponse(
        triage_priority=final_priority,
        urgency_score=_priority_score(final_priority),
        red_flags=rule_flags,
        recommended_actions=actions,
        referral_recommendation=_default_referral(final_priority),
        reasoning_summary=" ".join(reasoning_bits),
        uncertainty_level=uncertainty,
        data_gaps=data_gaps,
        audit_id=create_audit_id(),
        model_source="rule_engine_only",
        raw_model_output=None,
    )


def run_triage_assessment(request: TriageRequest) -> TriageResponse:
    rule_priority, rule_flags, rule_notes = evaluate_rules(request)
    prompt = build_triage_prompt(request, rule_notes)
    model_output, model_source = gemma_service.generate_structured_triage(prompt)

    if model_output is None:
        response = _fallback_response(request)
        save_assessment(request, response)
        return response

    response = validate_model_output(
        request=request,
        model_output=model_output,
        model_source=model_source,
        rule_priority=rule_priority,
        rule_flags=rule_flags,
        rule_notes=rule_notes,
    )
    save_assessment(request, response)
    return response

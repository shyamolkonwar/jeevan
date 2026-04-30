from app.schemas.triage import ContextDetails, PatientDetails, SymptomDetails, TriagePriority, TriageRequest, VitalSigns
from app.services.rules_service import evaluate_rules


def test_chest_pain_with_sweating_triggers_emergency_rule() -> None:
    request = TriageRequest(
        patient=PatientDetails(age=56, sex="male"),
        symptoms=SymptomDetails(
            chief_complaint="Chest pain",
            free_text="Severe chest pain with sweating for one hour",
            duration_hours=1,
        ),
        vitals=VitalSigns(),
        context=ContextDetails(location_type="rural_clinic"),
    )

    priority, red_flags, _ = evaluate_rules(request)

    assert priority == TriagePriority.emergency
    assert red_flags

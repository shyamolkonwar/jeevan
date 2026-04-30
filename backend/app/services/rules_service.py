import json
from pathlib import Path

from app.schemas.triage import RedFlag, TriagePriority, TriageRequest


def _load_rules() -> list[dict]:
    rules_path = Path(__file__).resolve().parent.parent / "data" / "protocols" / "triage_rules.json"
    return json.loads(rules_path.read_text())


RULES = _load_rules()
PRIORITY_ORDER = {
    TriagePriority.non_urgent: 1,
    TriagePriority.urgent: 2,
    TriagePriority.emergency: 3,
}


def _contains_all(text: str, keywords: list[str]) -> bool:
    lowered = text.lower()
    return all(keyword in lowered for keyword in keywords)


def evaluate_rules(request: TriageRequest) -> tuple[TriagePriority | None, list[RedFlag], list[str]]:
    combined_text = " ".join(
        [
            request.symptoms.chief_complaint,
            request.symptoms.free_text,
        ]
    ).lower()
    vitals = request.vitals

    highest_priority: TriagePriority | None = None
    red_flags: list[RedFlag] = []
    notes: list[str] = []

    for rule in RULES:
        keyword_match = True
        if rule.get("keywords"):
            keyword_match = _contains_all(combined_text, rule["keywords"])

        vitals_match = True
        for field, config in rule.get("vitals", {}).items():
            value = getattr(vitals, field)
            if value is None:
                vitals_match = False
                break
            minimum = config.get("min")
            maximum = config.get("max")
            if minimum is not None and value < minimum:
                vitals_match = False
            if maximum is not None and value > maximum:
                vitals_match = False
        if not keyword_match or not vitals_match:
            continue

        priority = TriagePriority(rule["priority"])
        if highest_priority is None or PRIORITY_ORDER[priority] > PRIORITY_ORDER[highest_priority]:
            highest_priority = priority

        red_flags.append(
            RedFlag(
                label=rule["label"],
                severity=rule["severity"],
                reason=rule["reason"],
            )
        )
        notes.append(rule["note"])

    return highest_priority, red_flags, notes


def infer_data_gaps(request: TriageRequest) -> list[str]:
    gaps: list[str] = []
    if request.vitals.temperature_c is None:
        gaps.append("temperature")
    if request.vitals.heart_rate_bpm is None:
        gaps.append("heart_rate")
    if request.vitals.respiratory_rate_bpm is None:
        gaps.append("respiratory_rate")
    if request.vitals.oxygen_saturation is None:
        gaps.append("oxygen_saturation")
    if request.vitals.systolic_bp is None or request.vitals.diastolic_bp is None:
        gaps.append("blood_pressure")
    if request.symptoms.duration_hours is None:
        gaps.append("symptom_duration")
    return gaps

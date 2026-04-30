import json
from datetime import datetime, timezone
from uuid import uuid4

from app.core.database import get_connection
from app.schemas.triage import TriageRequest, TriageResponse


def create_audit_id() -> str:
    return f"case-{uuid4().hex[:12]}"


def save_assessment(request: TriageRequest, response: TriageResponse) -> None:
    connection = get_connection()
    connection.execute(
        """
        INSERT INTO assessments (
            audit_id,
            created_at,
            patient_age,
            patient_sex,
            chief_complaint,
            triage_priority,
            urgency_score,
            uncertainty_level,
            model_source,
            reasoning_summary,
            request_json,
            response_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            response.audit_id,
            datetime.now(timezone.utc).isoformat(),
            request.patient.age,
            request.patient.sex,
            request.symptoms.chief_complaint,
            response.triage_priority.value,
            response.urgency_score,
            response.uncertainty_level.value,
            response.model_source,
            response.reasoning_summary,
            request.model_dump_json(),
            response.model_dump_json(),
        ),
    )
    connection.commit()
    connection.close()


def list_recent_assessments(limit: int = 20) -> list[dict]:
    connection = get_connection()
    rows = connection.execute(
        """
        SELECT audit_id, created_at, chief_complaint, triage_priority,
               urgency_score, uncertainty_level, model_source, reasoning_summary
        FROM assessments
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    connection.close()

    items = []
    for row in rows:
        items.append(
            {
                "audit_id": row["audit_id"],
                "created_at": row["created_at"],
                "chief_complaint": row["chief_complaint"],
                "triage_priority": row["triage_priority"],
                "urgency_score": row["urgency_score"],
                "uncertainty_level": row["uncertainty_level"],
                "model_source": row["model_source"],
                "reasoning_summary": row["reasoning_summary"],
            }
        )
    return items

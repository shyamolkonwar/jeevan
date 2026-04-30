from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class TriagePriority(str, Enum):
    emergency = "emergency"
    urgent = "urgent"
    non_urgent = "non_urgent"


class UncertaintyLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class ReferralUrgency(str, Enum):
    immediate = "immediate"
    same_day = "same_day"
    routine = "routine"
    local_monitoring = "local_monitoring"


class PatientDetails(BaseModel):
    age: int | None = Field(default=None, ge=0, le=120)
    sex: str | None = Field(default=None, max_length=32)


class SymptomDetails(BaseModel):
    chief_complaint: str = Field(min_length=3, max_length=160)
    free_text: str = Field(min_length=5, max_length=4000)
    duration_hours: int | None = Field(default=None, ge=0, le=24 * 365)


class VitalSigns(BaseModel):
    temperature_c: float | None = Field(default=None, ge=30, le=45)
    heart_rate_bpm: int | None = Field(default=None, ge=20, le=250)
    respiratory_rate_bpm: int | None = Field(default=None, ge=5, le=60)
    oxygen_saturation: float | None = Field(default=None, ge=40, le=100)
    systolic_bp: int | None = Field(default=None, ge=50, le=260)
    diastolic_bp: int | None = Field(default=None, ge=30, le=180)
    pain_score: int | None = Field(default=None, ge=0, le=10)


class ContextDetails(BaseModel):
    location_type: str | None = Field(default=None, max_length=64)


class TriageRequest(BaseModel):
    patient: PatientDetails
    symptoms: SymptomDetails
    vitals: VitalSigns = Field(default_factory=VitalSigns)
    image: str | None = None
    context: ContextDetails = Field(default_factory=ContextDetails)

    @field_validator("image")
    @classmethod
    def validate_image_size(cls, value: str | None) -> str | None:
        if value and len(value) > 8_000_000:
            raise ValueError("image payload is too large")
        return value


class RedFlag(BaseModel):
    label: str
    severity: str
    reason: str


class ReferralRecommendation(BaseModel):
    needed: bool
    urgency: ReferralUrgency
    facility_type: str


class TriageResponse(BaseModel):
    triage_priority: TriagePriority
    urgency_score: int = Field(ge=1, le=5)
    red_flags: list[RedFlag] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    referral_recommendation: ReferralRecommendation
    reasoning_summary: str
    uncertainty_level: UncertaintyLevel
    data_gaps: list[str] = Field(default_factory=list)
    audit_id: str
    model_source: str
    raw_model_output: dict[str, Any] | None = None

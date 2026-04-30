export type TriagePriority = "emergency" | "urgent" | "non_urgent";
export type UncertaintyLevel = "low" | "medium" | "high";

export interface TriageRequest {
  patient: {
    age?: number;
    sex?: string;
  };
  symptoms: {
    chief_complaint: string;
    free_text: string;
    duration_hours?: number;
  };
  vitals: {
    temperature_c?: number;
    heart_rate_bpm?: number;
    respiratory_rate_bpm?: number;
    oxygen_saturation?: number;
    systolic_bp?: number;
    diastolic_bp?: number;
    pain_score?: number;
  };
  image?: string | null;
  context: {
    location_type?: string;
  };
}

export interface RedFlag {
  label: string;
  severity: string;
  reason: string;
}

export interface TriageResponse {
  triage_priority: TriagePriority;
  urgency_score: number;
  red_flags: RedFlag[];
  recommended_actions: string[];
  referral_recommendation: {
    needed: boolean;
    urgency: string;
    facility_type: string;
  };
  reasoning_summary: string;
  uncertainty_level: UncertaintyLevel;
  data_gaps: string[];
  audit_id: string;
  model_source: string;
}

export interface HistoryItem {
  audit_id: string;
  created_at: string;
  chief_complaint: string;
  triage_priority: TriagePriority;
  urgency_score: number;
  uncertainty_level: UncertaintyLevel;
  model_source: string;
  reasoning_summary: string;
}

export interface HistoryResponse {
  items: HistoryItem[];
}

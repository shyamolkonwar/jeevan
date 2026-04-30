"use client";

import { FormEvent, useMemo, useState } from "react";

import { runTriage } from "@/lib/api";
import { TriageRequest, TriageResponse } from "@/types/triage";
import { TriageResultCard } from "@/components/triage-result-card";

const initialPayload: TriageRequest = {
  patient: {
    age: undefined,
    sex: "",
  },
  symptoms: {
    chief_complaint: "",
    free_text: "",
    duration_hours: undefined,
  },
  vitals: {
    temperature_c: undefined,
    heart_rate_bpm: undefined,
    respiratory_rate_bpm: undefined,
    oxygen_saturation: undefined,
    systolic_bp: undefined,
    diastolic_bp: undefined,
    pain_score: undefined,
  },
  image: null,
  context: {
    location_type: "rural_clinic",
  },
};

function parseNumber(value: string): number | undefined {
  if (!value.trim()) {
    return undefined;
  }
  const parsed = Number(value);
  return Number.isNaN(parsed) ? undefined : parsed;
}

export function TriageShell() {
  const [payload, setPayload] = useState<TriageRequest>(initialPayload);
  const [result, setResult] = useState<TriageResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canSubmit = useMemo(() => {
    return payload.symptoms.chief_complaint.trim().length >= 3 && payload.symptoms.free_text.trim().length >= 5;
  }, [payload]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!canSubmit) {
      setError("Enter at least a chief complaint and a symptom description.");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await runTriage(payload);
      setResult(response);
    } catch {
      setError("The local triage service could not complete this request.");
    } finally {
      setLoading(false);
    }
  }

  function resetForm() {
    setPayload(initialPayload);
    setResult(null);
    setError(null);
  }

  return (
    <section className="triage-grid">
      <form className="content-panel" onSubmit={handleSubmit}>
        <h2 className="panel-title">Patient Intake</h2>
        <p className="panel-subtitle">Capture the complaint, add available vitals, and generate a local triage assessment.</p>

        <div className="warning-banner">
          This tool supports triage prioritization only. It does not provide a diagnosis and should be used with human oversight.
        </div>

        <div className="section-grid">
          <label className="field-group">
            <span className="field-label">Patient age</span>
            <input
              className="field-input"
              inputMode="numeric"
              value={payload.patient.age ?? ""}
              onChange={(event) =>
                setPayload((current) => ({
                  ...current,
                  patient: { ...current.patient, age: parseNumber(event.target.value) },
                }))
              }
            />
          </label>

          <label className="field-group">
            <span className="field-label">Sex</span>
            <select
              className="field-select"
              value={payload.patient.sex ?? ""}
              onChange={(event) =>
                setPayload((current) => ({
                  ...current,
                  patient: { ...current.patient, sex: event.target.value },
                }))
              }
            >
              <option value="">Unknown or not stated</option>
              <option value="female">Female</option>
              <option value="male">Male</option>
              <option value="other">Other</option>
            </select>
          </label>

          <label className="field-group-full">
            <span className="field-label">Chief complaint</span>
            <input
              className="field-input"
              value={payload.symptoms.chief_complaint}
              onChange={(event) =>
                setPayload((current) => ({
                  ...current,
                  symptoms: { ...current.symptoms, chief_complaint: event.target.value },
                }))
              }
              placeholder="Example: fever and vomiting"
            />
          </label>

          <label className="field-group-full">
            <span className="field-label">Symptom description</span>
            <textarea
              className="field-textarea"
              value={payload.symptoms.free_text}
              onChange={(event) =>
                setPayload((current) => ({
                  ...current,
                  symptoms: { ...current.symptoms, free_text: event.target.value },
                }))
              }
              placeholder="Example: Fever for 3 days, vomiting since yesterday, weakness, poor oral intake."
            />
          </label>

          <label className="field-group">
            <span className="field-label">Duration in hours</span>
            <input
              className="field-input"
              inputMode="numeric"
              value={payload.symptoms.duration_hours ?? ""}
              onChange={(event) =>
                setPayload((current) => ({
                  ...current,
                  symptoms: { ...current.symptoms, duration_hours: parseNumber(event.target.value) },
                }))
              }
            />
          </label>

          <label className="field-group">
            <span className="field-label">Location type</span>
            <select
              className="field-select"
              value={payload.context.location_type ?? ""}
              onChange={(event) =>
                setPayload((current) => ({
                  ...current,
                  context: { ...current.context, location_type: event.target.value },
                }))
              }
            >
              <option value="rural_clinic">Rural clinic</option>
              <option value="community_outreach">Community outreach</option>
              <option value="district_hospital">District hospital</option>
            </select>
          </label>
        </div>

        <div className="section-divider">
          <h3 className="section-heading">Available Vitals</h3>
          <p className="section-copy">Enter only what is available. Missing data increases uncertainty.</p>
          <div className="section-grid">
            <label className="field-group">
              <span className="field-label">Temperature (C)</span>
              <input className="field-input" inputMode="decimal" value={payload.vitals.temperature_c ?? ""} onChange={(event) => setPayload((current) => ({ ...current, vitals: { ...current.vitals, temperature_c: parseNumber(event.target.value) } }))} />
            </label>
            <label className="field-group">
              <span className="field-label">Heart rate (bpm)</span>
              <input className="field-input" inputMode="numeric" value={payload.vitals.heart_rate_bpm ?? ""} onChange={(event) => setPayload((current) => ({ ...current, vitals: { ...current.vitals, heart_rate_bpm: parseNumber(event.target.value) } }))} />
            </label>
            <label className="field-group">
              <span className="field-label">Respiratory rate</span>
              <input className="field-input" inputMode="numeric" value={payload.vitals.respiratory_rate_bpm ?? ""} onChange={(event) => setPayload((current) => ({ ...current, vitals: { ...current.vitals, respiratory_rate_bpm: parseNumber(event.target.value) } }))} />
            </label>
            <label className="field-group">
              <span className="field-label">Oxygen saturation (%)</span>
              <input className="field-input" inputMode="decimal" value={payload.vitals.oxygen_saturation ?? ""} onChange={(event) => setPayload((current) => ({ ...current, vitals: { ...current.vitals, oxygen_saturation: parseNumber(event.target.value) } }))} />
            </label>
            <label className="field-group">
              <span className="field-label">Systolic BP</span>
              <input className="field-input" inputMode="numeric" value={payload.vitals.systolic_bp ?? ""} onChange={(event) => setPayload((current) => ({ ...current, vitals: { ...current.vitals, systolic_bp: parseNumber(event.target.value) } }))} />
            </label>
            <label className="field-group">
              <span className="field-label">Diastolic BP</span>
              <input className="field-input" inputMode="numeric" value={payload.vitals.diastolic_bp ?? ""} onChange={(event) => setPayload((current) => ({ ...current, vitals: { ...current.vitals, diastolic_bp: parseNumber(event.target.value) } }))} />
            </label>
            <label className="field-group">
              <span className="field-label">Pain score (0-10)</span>
              <input className="field-input" inputMode="numeric" value={payload.vitals.pain_score ?? ""} onChange={(event) => setPayload((current) => ({ ...current, vitals: { ...current.vitals, pain_score: parseNumber(event.target.value) } }))} />
            </label>
          </div>
        </div>

        {error ? <p className="warning-banner">{error}</p> : null}

        <div className="button-row">
          <button className="primary-button" type="submit" disabled={!canSubmit || loading}>
            {loading ? "Assessing locally..." : "Assess triage"}
          </button>
          <button className="ghost-button" type="button" onClick={resetForm}>
            Reset case
          </button>
        </div>
      </form>

      {result ? (
        <TriageResultCard result={result} />
      ) : (
        <aside className="result-card">
          <h2 className="panel-title">Assessment Output</h2>
          <p className="panel-subtitle">When you submit a case, the triage result appears here.</p>
          <div className="empty-state">
            The response will show triage priority, red flags, recommended actions, reasoning, uncertainty, and the local audit ID.
          </div>
        </aside>
      )}
    </section>
  );
}

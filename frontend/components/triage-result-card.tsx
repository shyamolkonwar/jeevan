import { TriageResponse } from "@/types/triage";

interface Props {
  result: TriageResponse;
}

function formatPriority(value: string) {
  return value.replace("_", " ");
}

export function TriageResultCard({ result }: Props) {
  return (
    <aside className="result-card">
      <div className="result-topline">
        <div>
          <p className="eyebrow">Triage result</p>
          <h2 className="panel-title">Action-focused local assessment</h2>
        </div>
        <span className={`priority-pill ${result.triage_priority}`}>{formatPriority(result.triage_priority)}</span>
      </div>

      <div className="detail-block">
        <h3 className="detail-title">Reasoning summary</h3>
        <p>{result.reasoning_summary}</p>
      </div>

      <div className="detail-block">
        <h3 className="detail-title">Red flags</h3>
        {result.red_flags.length ? (
          <ul className="stack-list">
            {result.red_flags.map((flag) => (
              <li key={`${flag.label}-${flag.reason}`}>
                <strong>{flag.label}:</strong> {flag.reason}
              </li>
            ))}
          </ul>
        ) : (
          <p>No explicit red flags were surfaced in this assessment.</p>
        )}
      </div>

      <div className="detail-block">
        <h3 className="detail-title">Recommended actions</h3>
        <ul className="list">
          {result.recommended_actions.map((action) => (
            <li key={action}>{action}</li>
          ))}
        </ul>
      </div>

      <div className="detail-block">
        <h3 className="detail-title">Missing data</h3>
        {result.data_gaps.length ? <p>{result.data_gaps.join(", ")}</p> : <p>No major data gaps were identified.</p>}
      </div>

      <div className="detail-block">
        <div className="meta-grid">
          <div className="meta-box">
            <span className="meta-label">Urgency score</span>
            <strong>{result.urgency_score} / 5</strong>
          </div>
          <div className="meta-box">
            <span className="meta-label">Uncertainty</span>
            <strong>{result.uncertainty_level}</strong>
          </div>
          <div className="meta-box">
            <span className="meta-label">Referral urgency</span>
            <strong>{result.referral_recommendation.urgency.replace("_", " ")}</strong>
          </div>
          <div className="meta-box">
            <span className="meta-label">Model source</span>
            <strong>{result.model_source}</strong>
          </div>
          <div className="meta-box">
            <span className="meta-label">Facility type</span>
            <strong>{result.referral_recommendation.facility_type.replaceAll("_", " ")}</strong>
          </div>
          <div className="meta-box">
            <span className="meta-label">Audit ID</span>
            <strong>{result.audit_id}</strong>
          </div>
        </div>
      </div>
    </aside>
  );
}

import { HistoryItem } from "@/types/triage";

interface Props {
  items: HistoryItem[];
}

export function HistoryList({ items }: Props) {
  if (!items.length) {
    return <section className="content-panel"><div className="empty-state">No local assessments have been stored yet.</div></section>;
  }

  return (
    <section className="history-grid">
      {items.map((item) => (
        <article className="history-card" key={item.audit_id}>
          <div className="history-head">
            <div>
              <p className="eyebrow">{new Date(item.created_at).toLocaleString()}</p>
              <h2 className="history-title">{item.chief_complaint}</h2>
            </div>
            <span className={`priority-pill ${item.triage_priority}`}>{item.triage_priority.replace("_", " ")}</span>
          </div>
          <p className="history-meta">Urgency score {item.urgency_score}/5 • Uncertainty {item.uncertainty_level} • Source {item.model_source}</p>
          <p>{item.reasoning_summary}</p>
          <p className="history-meta">Audit ID: {item.audit_id}</p>
        </article>
      ))}
    </section>
  );
}

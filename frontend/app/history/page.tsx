"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { HistoryList } from "@/components/history-list";
import { fetchHistory } from "@/lib/api";
import { HistoryResponse } from "@/types/triage";

export default function HistoryPage() {
  const [history, setHistory] = useState<HistoryResponse>({ items: [] });

  useEffect(() => {
    fetchHistory().then(setHistory).catch(() => setHistory({ items: [] }));
  }, []);

  return (
    <main className="page-shell">
      <section className="hero-panel compact">
        <div>
          <p className="eyebrow">Local Audit History</p>
          <h1>Recent assessments stored on this device.</h1>
          <p className="hero-copy">
            Audit history shows how the system classified recent cases and makes the triage layer reviewable.
          </p>
        </div>
        <div className="hero-actions">
          <Link href="/" className="secondary-link">
            Return to triage intake
          </Link>
        </div>
      </section>
      <HistoryList items={history.items} />
    </main>
  );
}

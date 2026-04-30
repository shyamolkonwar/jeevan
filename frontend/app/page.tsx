import Link from "next/link";

import { TriageShell } from "@/components/triage-shell";

export default function HomePage() {
  return (
    <main className="page-shell">
      <section className="hero-panel">
        <div>
          <p className="eyebrow">Offline Clinical Triage MVP</p>
          <h1>Safer first decisions when the clinic has no specialist and no internet.</h1>
          <p className="hero-copy">
            This system supports triage prioritization for frontline health workers. It does not diagnose.
            It structures symptoms, checks danger signs, and produces a local, explainable recommendation.
          </p>
        </div>
        <div className="hero-actions">
          <Link href="/history" className="secondary-link">
            View local assessment history
          </Link>
        </div>
      </section>
      <TriageShell />
    </main>
  );
}

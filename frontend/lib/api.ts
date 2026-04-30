import { HistoryResponse, TriageRequest, TriageResponse } from "@/types/triage";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function runTriage(payload: TriageRequest): Promise<TriageResponse> {
  const response = await fetch(`${API_BASE_URL}/api/triage`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error("Triage request failed");
  }

  return response.json();
}

export async function fetchHistory(): Promise<HistoryResponse> {
  const response = await fetch(`${API_BASE_URL}/api/history`, {
    cache: "no-store",
  });

  if (!response.ok) {
    return { items: [] };
  }

  return response.json();
}

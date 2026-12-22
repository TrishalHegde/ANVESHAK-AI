import type {
  InvestigationCreateResponse,
  InvestigationReportResponse,
  ReportLanguage,
} from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

export async function createInvestigation(
  message: string,
  reportLanguage: ReportLanguage
): Promise<InvestigationCreateResponse> {
  const response = await fetch(`${API_BASE}/api/v1/investigations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      report_language: reportLanguage,
    }),
  });

  if (!response.ok) {
    let detail = "Failed to start investigation.";
    try {
      const data = await response.json();
      if (data?.detail) detail = String(data.detail);
    } catch {
      // ignore json parse error
    }
    throw new Error(detail);
  }

  return response.json();
}

export async function getInvestigation(
  id: string
): Promise<InvestigationReportResponse> {
  const response = await fetch(`${API_BASE}/api/v1/investigations/${encodeURIComponent(id)}`, {
    method: "GET",
    cache: "no-store",
  });

  if (!response.ok) {
    let detail = "Could not fetch investigation report.";
    try {
      const data = await response.json();
      if (data?.detail) detail = String(data.detail);
    } catch {
      // ignore
    }
    throw new Error(detail);
  }

  return response.json();
}

export async function checkBackendHealth(): Promise<{
  status: string;
  groq_configured?: boolean;
  tavily_configured?: boolean;
  database_mode?: string;
} | null> {
  try {
    const response = await fetch(`${API_BASE}/api/v1/health`, {
      cache: "no-store",
    });
    if (!response.ok) return null;
    return response.json();
  } catch {
    return null;
  }
}

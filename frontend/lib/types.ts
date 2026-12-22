export type ReportLanguage = string;

export type VerdictType =
  | "TRUE"
  | "FALSE"
  | "PARTIALLY_TRUE"
  | "MISLEADING"
  | "UNVERIFIED"
  | "OPINION"
  | "MIXED";

export interface MessageInterpretation {
  language: string;
  subject: string;
  entities: string[];
  dates_and_locations: string[];
  message_type: string;
  summary: string;
}

export interface CriticalPhraseSignal {
  phrase: string;
  category: string;
  severity: "low" | "medium" | "high";
  explanation: string;
}

export interface EmotionSignal {
  category: string;
  intensity: "low" | "medium" | "high";
  evidence: string;
}

export interface BehaviouralPattern {
  type: string;
  evidence: string;
  explanation: string;
}

export interface LinguisticAnalysisReport {
  critical_phrases: CriticalPhraseSignal[];
  emotion_analysis: EmotionSignal[];
  behavioural_patterns: BehaviouralPattern[];
}

export interface EvidenceItem {
  source_title: string;
  source_url: string;
  publisher?: string | null;
  publication_date?: string | null;
  relevant_excerpt?: string | null;
  evidence_direction: "supports" | "contradicts" | "contextual";
  source_type: string;
  extraction_limited?: boolean;
}

export interface StatementReportItem {
  id: string;
  statement_code?: string | null;
  statement_text: string;
  statement_type: string;
  attributed_entity?: string | null;
  attribution_status?: string | null;
  verdict?: string | null;
  explanation?: string | null;
  evidence_status?: string | null;
  evidence: EvidenceItem[];
}

export interface InvestigationCreateResponse {
  investigation_id: string;
  status: string;
}

export interface InvestigationReportResponse {
  investigation_id: string;
  status: "processing" | "completed" | "failed" | string;
  current_stage?: string | null;
  original_message: string;
  verdict?: VerdictType | string | null;
  summary?: string | null;
  recommendation?: string | null;
  language?: string | null;
  report_language: ReportLanguage;
  interpretation?: MessageInterpretation | null;
  statements: StatementReportItem[];
  linguistic_analysis: LinguisticAnalysisReport;
  sources: EvidenceItem[];
  metadata?: {
    model_name?: string | null;
    prompt_version?: string | null;
  };
  error_message?: string | null;
  created_at?: string | null;
}

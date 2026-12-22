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
  role?: string;
  category?: string;
  report_schema_version?: string;
  risk_classification?: string | null;
  domain_analysis?: Record<string, unknown> | null;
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

// ---- Multimodal Media Investigation Types ----

export type MediaType = "image" | "video";

export interface MediaMetadata {
  media_type: MediaType;
  mime_type: string;
  file_size_bytes: number;
  sha256_hash: string;
  perceptual_hash?: string | null;
  width?: number | null;
  height?: number | null;
  duration_seconds?: number | null;
  frame_rate?: number | null;
  has_audio?: boolean | null;
  exif_available: boolean;
  exif_summary: Record<string, string>;
  metadata_note?: string | null;
}

export interface OCRResult {
  status: string;
  provider: string;
  raw_text: string;
  blocks: string[];
  note?: string | null;
}

export interface VisualObservation {
  status: string;
  provider?: string | null;
  observable_description: string;
  objects: string[];
  visible_text: string[];
  landmarks_or_setting: string[];
  limitations?: string | null;
}

export interface TranscriptSegment {
  start_seconds: number;
  end_seconds: number;
  text: string;
  speaker?: string | null;
}

export interface AudioTranscript {
  status: string;
  provider?: string | null;
  language?: string | null;
  full_text: string;
  segments: TranscriptSegment[];
  note?: string | null;
}

export interface VideoTimelineEntry {
  timestamp_seconds: number;
  timestamp_label: string;
  frame_index: number;
  visual_description: string;
  ocr_text: string;
  transcript_excerpt: string;
  relevant_claims: string[];
  extraction_reason: string;
}

export interface CrossModalSignal {
  signal_type: string;
  severity: "low" | "medium" | "high";
  description: string;
  is_conclusive_proof: boolean;
}

export interface DetectorFinding {
  detection_method: string;
  model_or_tool: string;
  result: string;
  confidence_score?: number | null;
  limitations: string;
}

export interface ProvenanceReport {
  c2pa_status: string;
  tool_used: string;
  issuer?: string | null;
  editing_history: string[];
  notes: string;
}

export interface MediaAuthenticityReport {
  overall_label: string;
  ai_generation_label: string;
  manipulation_label: string;
  provenance: ProvenanceReport;
  detector_findings: DetectorFinding[];
  limitations: string[];
  summary: string;
}

export interface EarlierAppearance {
  title: string;
  url: string;
  publisher?: string | null;
  publication_date?: string | null;
  match_type: string;
  similarity_note?: string | null;
  excerpt?: string | null;
}

export interface ContextVerificationReport {
  accompanying_description: string;
  context_accuracy: string;
  original_context_summary?: string | null;
  earlier_appearances: EarlierAppearance[];
  reverse_search_performed: boolean;
  reverse_search_note: string;
  explanation: string;
}

export interface FinalMultidimensionalAssessment {
  media_authenticity: string;
  context_accuracy: string;
  claim_accuracy: string;
  attribution_accuracy: string;
  provenance_status: string;
}

export interface MediaInvestigationCreateResponse {
  investigation_id: string;
  media_type: MediaType;
  status: string;
}

export interface MediaInvestigationReportResponse {
  investigation_id: string;
  media_type: MediaType;
  status: string;
  current_stage?: string | null;
  report_language: ReportLanguage;
  detected_language?: string | null;
  accompanying_message: string;
  media_info?: MediaMetadata | null;
  ocr?: OCRResult | null;
  visual_observation?: VisualObservation | null;
  transcript?: AudioTranscript | null;
  cross_modal_signals: CrossModalSignal[];
  authenticity?: MediaAuthenticityReport | null;
  context_verification?: ContextVerificationReport | null;
  statements: StatementReportItem[];
  timeline: VideoTimelineEntry[];
  evidence: EvidenceItem[];
  final_assessment?: FinalMultidimensionalAssessment | null;
  summary?: string | null;
  recommendation?: string | null;
  metadata?: {
    model_name?: string | null;
    prompt_version?: string | null;
  };
  error_message?: string | null;
  created_at?: string | null;
}

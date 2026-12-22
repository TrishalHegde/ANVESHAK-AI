from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from app.schemas.authenticity import AuthenticityLabel, MediaAuthenticityReport, ProvenanceStatus
from app.schemas.evidence import EvidenceItem
from app.schemas.media import (
    AudioTranscript,
    CrossModalSignal,
    EarlierAppearance,
    MediaMetadata,
    MediaType,
    OCRResult,
    VideoTimelineEntry,
    VisualObservation,
)
from app.schemas.report import StatementReportItem

ContextAccuracyLabel = Literal["SUPPORTED", "MISLEADING", "FALSE", "UNVERIFIED"]


class ContextVerificationReport(BaseModel):
    accompanying_description: str = ""
    context_accuracy: ContextAccuracyLabel = "UNVERIFIED"
    original_context_summary: Optional[str] = None
    earlier_appearances: List[EarlierAppearance] = Field(default_factory=list)
    reverse_search_performed: bool = False
    reverse_search_note: str = ""
    explanation: str = ""


class FinalMultidimensionalAssessment(BaseModel):
    media_authenticity: AuthenticityLabel = "NOT_ASSESSED"
    context_accuracy: ContextAccuracyLabel = "UNVERIFIED"
    claim_accuracy: str = "UNVERIFIED"
    attribution_accuracy: str = "NOT_ASSESSED"
    provenance_status: ProvenanceStatus = "UNAVAILABLE"


class MediaInvestigationCreateResponse(BaseModel):
    investigation_id: str
    media_type: MediaType
    status: str = "processing"


class MediaInvestigationReportResponse(BaseModel):
    investigation_id: str
    media_type: MediaType
    status: str
    current_stage: Optional[str] = None
    report_language: str = "en"
    detected_language: Optional[str] = None
    accompanying_message: str = ""
    media_info: Optional[MediaMetadata] = None
    ocr: Optional[OCRResult] = None
    visual_observation: Optional[VisualObservation] = None
    transcript: Optional[AudioTranscript] = None
    cross_modal_signals: List[CrossModalSignal] = Field(default_factory=list)
    authenticity: Optional[MediaAuthenticityReport] = None
    context_verification: Optional[ContextVerificationReport] = None
    statements: List[StatementReportItem] = Field(default_factory=list)
    timeline: List[VideoTimelineEntry] = Field(default_factory=list)
    evidence: List[EvidenceItem] = Field(default_factory=list)
    final_assessment: Optional[FinalMultidimensionalAssessment] = None
    summary: Optional[str] = None
    recommendation: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None
    created_at: Optional[str] = None

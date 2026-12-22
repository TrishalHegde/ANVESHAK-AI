from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.evidence import EvidenceItem
from app.schemas.message import (
    BehaviouralPattern,
    CriticalPhraseSignal,
    EmotionSignal,
    MessageInterpretation,
)


class StatementReportItem(BaseModel):
    id: str
    statement_code: Optional[str] = None
    statement_text: str
    statement_type: str
    attributed_entity: Optional[str] = None
    attribution_status: Optional[str] = None
    verdict: Optional[str] = None
    explanation: Optional[str] = None
    evidence_status: Optional[str] = None
    evidence: List[EvidenceItem] = Field(default_factory=list)


class LinguisticAnalysisReport(BaseModel):
    critical_phrases: List[CriticalPhraseSignal] = Field(default_factory=list)
    emotion_analysis: List[EmotionSignal] = Field(default_factory=list)
    behavioural_patterns: List[BehaviouralPattern] = Field(default_factory=list)


class InvestigationReportResponse(BaseModel):
    investigation_id: str
    status: str
    current_stage: Optional[str] = None
    role: str = "general"
    category: str = "suspicious_message"
    report_schema_version: str = "1.0"
    risk_classification: Optional[str] = None
    domain_analysis: Optional[Dict[str, Any]] = None
    original_message: str
    verdict: Optional[str] = None
    summary: Optional[str] = None
    recommendation: Optional[str] = None
    language: Optional[str] = None
    report_language: str = "en"
    interpretation: Optional[MessageInterpretation] = None
    statements: List[StatementReportItem] = Field(default_factory=list)
    linguistic_analysis: LinguisticAnalysisReport = Field(
        default_factory=LinguisticAnalysisReport
    )
    sources: List[EvidenceItem] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None
    created_at: Optional[str] = None

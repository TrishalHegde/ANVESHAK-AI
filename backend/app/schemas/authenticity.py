from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

AuthenticityLabel = Literal[
    "AUTHENTICITY_SUPPORTED",
    "MANIPULATION_DETECTED",
    "SYNTHETIC_MEDIA_SUSPECTED",
    "INCONCLUSIVE",
    "NOT_ASSESSED",
]

ProvenanceStatus = Literal["VALID", "INVALID", "ABSENT", "UNAVAILABLE"]


class DetectorFinding(BaseModel):
    detection_method: str
    model_or_tool: str
    result: AuthenticityLabel = "NOT_ASSESSED"
    confidence_score: Optional[float] = None
    limitations: str


class ProvenanceReport(BaseModel):
    c2pa_status: ProvenanceStatus = "UNAVAILABLE"
    tool_used: str = "metadata_and_c2pa_inspector"
    issuer: Optional[str] = None
    editing_history: List[str] = Field(default_factory=list)
    notes: str = "Absence of Content Credentials does not prove manipulation."


class MediaAuthenticityReport(BaseModel):
    overall_label: AuthenticityLabel = "NOT_ASSESSED"
    ai_generation_label: AuthenticityLabel = "NOT_ASSESSED"
    manipulation_label: AuthenticityLabel = "NOT_ASSESSED"
    provenance: ProvenanceReport = Field(default_factory=ProvenanceReport)
    detector_findings: List[DetectorFinding] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)
    summary: str = ""

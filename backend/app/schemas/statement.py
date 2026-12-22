from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

StatementType = Literal[
    "FACTUAL_CLAIM",
    "ATTRIBUTION_CLAIM",
    "OPINION",
    "MIXED",
    "PREDICTION",
    "INSTRUCTION",
    "QUESTION",
]

AttributionStatus = Literal[
    "VERIFIED",
    "PARTIALLY_VERIFIED",
    "MISATTRIBUTED",
    "NOT_VERIFIED",
    "UNVERIFIED",
]

VerdictType = Literal[
    "TRUE",
    "FALSE",
    "PARTIALLY_TRUE",
    "MISLEADING",
    "UNVERIFIED",
    "OPINION",
    "MIXED",
]


class ExtractedStatement(BaseModel):
    id: str
    text: str
    type: StatementType
    attributed_entity: Optional[str] = None
    alleged_quote: Optional[str] = None


class StatementExtractionOutput(BaseModel):
    statements: List[ExtractedStatement] = Field(default_factory=list)


class SearchQueryOutput(BaseModel):
    queries: List[str] = Field(default_factory=list)


class AttributionEvaluationOutput(BaseModel):
    attribution_status: AttributionStatus = "UNVERIFIED"
    explanation: str = ""
    supporting_urls: List[str] = Field(default_factory=list)
    contradicting_urls: List[str] = Field(default_factory=list)
    context_notes: Optional[str] = None


class EvidenceEvaluationOutput(BaseModel):
    evidence_status: Literal[
        "no_evidence",
        "supports",
        "contradicts",
        "conflicting",
        "outdated_or_incomplete",
    ] = "no_evidence"
    verdict: Literal[
        "TRUE",
        "FALSE",
        "PARTIALLY_TRUE",
        "MISLEADING",
        "UNVERIFIED",
    ] = "UNVERIFIED"
    explanation: str = ""
    supporting_urls: List[str] = Field(default_factory=list)
    contradicting_urls: List[str] = Field(default_factory=list)
    limitations: Optional[str] = None


class FinalSynthesisOutput(BaseModel):
    summary: str = ""
    recommendation: str = ""

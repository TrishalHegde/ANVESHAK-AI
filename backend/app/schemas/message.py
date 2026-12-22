from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


SupportedReportLanguage = Literal[
    # Indian (12)
    "en", "hi", "kn", "ta", "te", "ml", "mr", "bn", "gu", "pa", "ur", "or",
    # European (14)
    "fr", "de", "es", "pt", "it", "nl", "ru", "uk", "pl", "el", "sv", "no", "da", "fi",
    # Other International (11)
    "ar", "zh", "ja", "ko", "tr", "id", "ms", "th", "vi", "sw", "fa",
]


class InvestigationCreateRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    report_language: SupportedReportLanguage = "en"
    role: Optional[str] = None
    category: Optional[str] = None

    @field_validator("message")
    @classmethod
    def strip_message(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message cannot be empty or whitespace only.")
        return cleaned


class InvestigationCreateResponse(BaseModel):
    investigation_id: str
    status: str = "processing"


class MessageInterpretation(BaseModel):
    language: str = "en"
    subject: str = ""
    entities: List[str] = Field(default_factory=list)
    dates_and_locations: List[str] = Field(default_factory=list)
    message_type: str = "forwarded_claim"
    summary: str = ""


class CriticalPhraseSignal(BaseModel):
    phrase: str
    category: str
    severity: Literal["low", "medium", "high"] = "low"
    explanation: str


class EmotionSignal(BaseModel):
    category: str
    intensity: Literal["low", "medium", "high"] = "low"
    evidence: str


class BehaviouralPattern(BaseModel):
    type: str
    evidence: str
    explanation: str


class LinguisticAnalysisOutput(BaseModel):
    signals: List[CriticalPhraseSignal] = Field(default_factory=list)
    emotions: List[EmotionSignal] = Field(default_factory=list)
    patterns: List[BehaviouralPattern] = Field(default_factory=list)

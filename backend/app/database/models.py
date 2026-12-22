from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, List, Optional

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_uuid() -> str:
    return str(uuid.uuid4())


class Investigation(Base):
    """Table 1: investigations (TRD Section 10)."""

    __tablename__ = "investigations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    original_message: Mapped[str] = mapped_column(Text, nullable=False)
    detected_language: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    report_language: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    overall_verdict: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="processing")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    # Role-aware investigation metadata
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="general")
    category: Mapped[str] = mapped_column(String(64), nullable=False, default="suspicious_message")
    report_schema_version: Mapped[str] = mapped_column(String(16), nullable=False, default="1.0")
    risk_classification: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    domain_analysis: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    # Traceability & report metadata
    recommendation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    interpretation: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    model_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    prompt_version: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    current_stage: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    statements: Mapped[List["Statement"]] = relationship(
        "Statement", back_populates="investigation", cascade="all, delete-orphan"
    )
    linguistic_analysis: Mapped[Optional["LinguisticAnalysis"]] = relationship(
        "LinguisticAnalysis",
        back_populates="investigation",
        uselist=False,
        cascade="all, delete-orphan",
    )


class Statement(Base):
    """Table 2: statements (TRD Section 10)."""

    __tablename__ = "statements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    investigation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    statement_code: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    statement_text: Mapped[str] = mapped_column(Text, nullable=False)
    statement_type: Mapped[str] = mapped_column(String(32), nullable=False)
    attributed_entity: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    attribution_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    verdict: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evidence_status: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    investigation: Mapped["Investigation"] = relationship("Investigation", back_populates="statements")
    evidence_records: Mapped[List["Evidence"]] = relationship(
        "Evidence", back_populates="statement", cascade="all, delete-orphan"
    )


class Evidence(Base):
    """Table 3: evidence (TRD Section 10)."""

    __tablename__ = "evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    statement_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("statements.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_title: Mapped[str] = mapped_column(String(512), nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    publisher: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    publication_date: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    relevant_excerpt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evidence_direction: Mapped[str] = mapped_column(String(32), nullable=False, default="contextual")
    source_type: Mapped[str] = mapped_column(String(64), nullable=False, default="news")

    statement: Mapped["Statement"] = relationship("Statement", back_populates="evidence_records")


class LinguisticAnalysis(Base):
    """Table 4: linguistic_analysis (TRD Section 10)."""

    __tablename__ = "linguistic_analysis"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    investigation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("investigations.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    critical_phrases: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    emotion_analysis: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    behavioural_patterns: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)

    investigation: Mapped["Investigation"] = relationship(
        "Investigation", back_populates="linguistic_analysis"
    )


class MediaInvestigation(Base):
    """Table 5: Multimodal media investigations (image & video)."""

    __tablename__ = "media_investigations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    media_type: Mapped[str] = mapped_column(String(16), nullable=False)  # image | video
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="processing")
    current_stage: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    report_language: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    detected_language: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    accompanying_message: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    # Structured JSON payloads for clean separation of dimensions
    media_info: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    ocr_result: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    visual_observation: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    transcript: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    cross_modal_signals: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    authenticity_report: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    context_report: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    statements_data: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    timeline_data: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    evidence_data: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    final_assessment: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    model_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    prompt_version: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

